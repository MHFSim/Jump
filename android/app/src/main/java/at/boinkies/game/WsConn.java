package at.boinkies.game;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.ArrayDeque;

/** Eine WebSocket-Verbindung (nur Textnachrichten), für beide Seiten: Server und Mitspieler. */
final class WsConn {
    interface Handler { void onText(WsConn c, String s); void onClosed(WsConn c); }
    static final int MAX_FRAME = 16 * 1024, MAX_QUEUE = 400;

    final int id;
    private final Socket sock;
    private final DataInputStream in;
    private final OutputStream out;
    private final boolean mask;             // Mitspieler müssen maskieren, der Server nicht
    private final Handler handler;
    private final ArrayDeque<byte[]> queue = new ArrayDeque<>();
    private final SecureRandom rnd = new SecureRandom();
    private volatile boolean closed;

    WsConn(int id, Socket sock, DataInputStream in, OutputStream out, boolean mask, Handler handler) {
        this.id = id; this.sock = sock; this.in = in; this.out = out; this.mask = mask; this.handler = handler;
    }

    void start() {
        Thread w = new Thread(this::writeLoop, "ws-out-" + id); w.setDaemon(true); w.start();
        Thread r = new Thread(this::readLoop, "ws-in-" + id); r.setDaemon(true); r.start();
    }

    void send(String s) { enqueue(frame(1, s.getBytes(StandardCharsets.UTF_8))); }

    private void enqueue(byte[] f) {
        synchronized (queue) {
            if (closed) return;
            if (queue.size() >= MAX_QUEUE) queue.pollFirst();   // zu langsames Handy: Ältestes weglassen
            queue.addLast(f); queue.notify();
        }
    }

    private byte[] frame(int op, byte[] d) {
        ByteArrayOutputStream b = new ByteArrayOutputStream(d.length + 14);
        b.write(0x80 | op);
        int m = mask ? 0x80 : 0;
        if (d.length < 126) b.write(m | d.length);
        else { b.write(m | 126); b.write(d.length >> 8); b.write(d.length); }
        if (mask) {
            byte[] k = new byte[4]; rnd.nextBytes(k); b.write(k, 0, 4);
            byte[] e = new byte[d.length];
            for (int i = 0; i < d.length; i++) e[i] = (byte) (d[i] ^ k[i & 3]);
            d = e;
        }
        b.write(d, 0, d.length);
        return b.toByteArray();
    }

    private void writeLoop() {
        try {
            while (true) {
                byte[] f;
                synchronized (queue) {
                    while (queue.isEmpty() && !closed) queue.wait();
                    if (closed) return;
                    f = queue.pollFirst();
                }
                out.write(f); out.flush();
            }
        } catch (IOException | InterruptedException e) { close(); }
    }

    private void readLoop() {
        ByteArrayOutputStream part = null;
        try {
            while (!closed) {
                int b0 = in.readUnsignedByte(), b1 = in.readUnsignedByte(), op = b0 & 15;
                long len = b1 & 127;
                if (len == 126) len = in.readUnsignedShort(); else if (len == 127) len = in.readLong();
                if (len < 0 || len > MAX_FRAME) break;
                byte[] k = null;
                if ((b1 & 0x80) != 0) { k = new byte[4]; in.readFully(k); }
                byte[] d = new byte[(int) len]; in.readFully(d);
                if (k != null) for (int i = 0; i < d.length; i++) d[i] ^= k[i & 3];
                if (op == 8) break;
                if (op == 9) { enqueue(frame(10, d)); continue; }
                if (op == 10) continue;
                if (op == 1 || op == 0) {
                    boolean fin = (b0 & 0x80) != 0;
                    if (op == 1 && fin) { handler.onText(this, new String(d, StandardCharsets.UTF_8)); continue; }
                    if (op == 1) part = new ByteArrayOutputStream();
                    if (part == null || part.size() + d.length > MAX_FRAME) break;
                    part.write(d, 0, d.length);
                    if (fin) { handler.onText(this, new String(part.toByteArray(), StandardCharsets.UTF_8)); part = null; }
                }
            }
        } catch (IOException e) { /* Verbindung weg */ }
        close();
    }

    void close() {
        synchronized (queue) { if (closed) return; closed = true; queue.notifyAll(); }
        try { sock.close(); } catch (IOException e) { /* egal */ }
        handler.onClosed(this);
    }
}
