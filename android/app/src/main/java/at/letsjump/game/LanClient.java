package at.letsjump.game;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;

/** Verbindung eines Mitspielers (App) zum Handy des Gastgebers. */
final class LanClient implements WsConn.Handler {
    interface Listener { void onOpen(LanClient c); void onText(LanClient c, String s); void onClose(LanClient c, String why); }
    /** Damit die Verbindung sicher über das WLAN läuft, auch wenn es kein Internet hat. */
    interface Binder { void bind(Socket s) throws IOException; }

    private final Listener l;
    private volatile WsConn conn;
    private volatile boolean dead;
    LanClient(Listener l) { this.l = l; }

    void connect(String host, int port, Binder b) {
        Thread t = new Thread(() -> {
            Socket s = new Socket();
            try {
                if (b != null) b.bind(s);
                s.setTcpNoDelay(true); s.connect(new InetSocketAddress(host, port), 4000); s.setSoTimeout(6000);
                byte[] k = new byte[16]; new SecureRandom().nextBytes(k); String key = B64.enc(k);
                OutputStream out = s.getOutputStream();
                out.write(("GET /ws HTTP/1.1\r\nHost: " + host + ":" + port + "\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: " + key + "\r\nSec-WebSocket-Version: 13\r\n\r\n").getBytes(StandardCharsets.ISO_8859_1));
                out.flush();
                DataInputStream in = new DataInputStream(new BufferedInputStream(s.getInputStream()));
                String head = LanServer.readHead(in);
                if (!head.startsWith("HTTP/1.1 101") || !LanServer.accept(key).equals(LanServer.header(head, "Sec-WebSocket-Accept"))) { s.close(); fail(head.startsWith("HTTP/1.1 503") ? "voll" : "abgelehnt"); return; }
                s.setSoTimeout(15000);
                WsConn c = new WsConn(0, s, in, out, true, this);
                conn = c; if (dead) { s.close(); return; }
                l.onOpen(this); c.start();
            } catch (IOException e) { try { s.close(); } catch (IOException x) { /* egal */ } fail("nicht erreichbar"); }
        }, "lan-client");
        t.setDaemon(true); t.start();
    }

    private void fail(String why) { if (!dead) { dead = true; l.onClose(this, why); } }
    void send(String s) { WsConn c = conn; if (c != null) c.send(s); }
    void close() { dead = true; WsConn c = conn; if (c != null) c.close(); }
    @Override public void onText(WsConn c, String s) { if (!dead) l.onText(this, s); }
    @Override public void onClosed(WsConn c) { fail("getrennt"); }
}
