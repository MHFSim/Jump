package at.boinkies.game;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.BufferedInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Der Spielserver auf dem Handy des Gastgebers. Nur im eigenen WLAN oder Hotspot erreichbar.
 * GET /    liefert das Spiel selbst (für iPhones und alle ohne App: Adresse im Browser öffnen)
 * GET /ws  Verbindung zum Mitspielen; jede Nachricht geht an alle anderen und an den Gastgeber
 */
final class LanServer implements WsConn.Handler {
    interface Listener { void onJoin(int conn); void onText(int conn, String s); void onLeave(int conn); }
    static final int PORT = 47800, PORTS = 10, MAX_GUESTS = 9;

    private final byte[] page;
    private final Listener listener;
    private final Map<Integer, WsConn> conns = new ConcurrentHashMap<>();
    private final AtomicInteger next = new AtomicInteger(1), open = new AtomicInteger();
    private ServerSocket ss;
    private volatile boolean stopped;
    private volatile String info = "{}";

    LanServer(byte[] page, Listener l) { this.page = page; this.listener = l; }

    /** @return der belegte Port */
    int start() throws IOException {
        IOException last = null;
        for (int i = 0; i < PORTS; i++) {
            ServerSocket s = new ServerSocket();
            try { s.setReuseAddress(true); s.bind(new InetSocketAddress(PORT + i), 20); ss = s; break; }
            catch (IOException e) { last = e; s.close(); }
        }
        if (ss == null) throw last;
        Thread t = new Thread(this::acceptLoop, "lan-server"); t.setDaemon(true); t.start();
        return ss.getLocalPort();
    }

    void setInfo(String js) { info = js; }
    String info() { return info; }
    int guests() { return conns.size(); }

    void send(String s) { for (WsConn c : conns.values()) c.send(s); }

    void stop() {
        stopped = true;
        try { ss.close(); } catch (IOException e) { /* egal */ }
        for (WsConn c : conns.values()) c.close();
        conns.clear();
    }

    private void acceptLoop() {
        while (!stopped) {
            try {
                Socket s = ss.accept();
                if (open.get() > 40) { s.close(); continue; }
                Thread t = new Thread(() -> { open.incrementAndGet(); try { serve(s); } catch (Exception e) { quiet(s); } finally { open.decrementAndGet(); } }, "lan-req");
                t.setDaemon(true); t.start();
            } catch (IOException e) { if (stopped) return; }
        }
    }

    private static void quiet(Socket s) { try { s.close(); } catch (IOException e) { /* egal */ } }

    static String readHead(InputStream in) throws IOException {
        ByteArrayOutputStream b = new ByteArrayOutputStream(); int st = 0, c;
        while (st < 4) {
            if ((c = in.read()) < 0 || b.size() > 8192) throw new IOException("Kopf");
            b.write(c); st = c == (st % 2 == 0 ? '\r' : '\n') ? st + 1 : c == '\r' ? 1 : 0;
        }
        return new String(b.toByteArray(), StandardCharsets.ISO_8859_1);
    }

    static String header(String head, String name) {
        String n = name.toLowerCase(Locale.ROOT) + ":";
        for (String l : head.split("\r\n")) if (l.toLowerCase(Locale.ROOT).startsWith(n)) return l.substring(n.length()).trim();
        return null;
    }

    static String accept(String key) {
        try {
            byte[] h = MessageDigest.getInstance("SHA-1").digest((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").getBytes(StandardCharsets.ISO_8859_1));
            return B64.enc(h);
        } catch (java.security.NoSuchAlgorithmException e) { throw new IllegalStateException(e); }
    }

    private void serve(Socket s) throws IOException {
        s.setTcpNoDelay(true); s.setSoTimeout(8000);
        DataInputStream in = new DataInputStream(new BufferedInputStream(s.getInputStream()));
        OutputStream out = s.getOutputStream();
        String head = readHead(in), path = head.split(" ", 3)[1];
        int q = path.indexOf('?'); if (q >= 0) path = path.substring(0, q);
        if (!head.startsWith("GET ")) { reply(out, "405 Method Not Allowed", "text/plain", new byte[0]); quiet(s); return; }
        if (path.equals("/ws")) {
            String key = header(head, "Sec-WebSocket-Key"), origin = header(head, "Origin"), host = header(head, "Host");
            // fremde Webseiten dürfen sich nicht ins Spiel verbinden
            boolean ours = origin == null || origin.equalsIgnoreCase("http://" + host);
            if (key == null || !ours || conns.size() >= MAX_GUESTS) { reply(out, conns.size() >= MAX_GUESTS ? "503 Full" : "403 Forbidden", "text/plain", new byte[0]); quiet(s); return; }
            out.write(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: " + accept(key) + "\r\n\r\n").getBytes(StandardCharsets.ISO_8859_1));
            out.flush(); s.setSoTimeout(15000);     // jedes Handy meldet sich mehrmals pro Sekunde
            WsConn c = new WsConn(next.getAndIncrement(), s, in, out, false, this);
            conns.put(c.id, c); listener.onJoin(c.id); c.start(); return;
        }
        if (path.equals("/") || path.equals("/index.html")) reply(out, "200 OK", "text/html; charset=utf-8", page);
        else if (path.equals("/info")) reply(out, "200 OK", "application/json; charset=utf-8", info.getBytes(StandardCharsets.UTF_8));
        else reply(out, "404 Not Found", "text/plain", new byte[0]);
        quiet(s);
    }

    private static void reply(OutputStream out, String st, String type, byte[] body) throws IOException {
        out.write(("HTTP/1.1 " + st + "\r\nContent-Type: " + type + "\r\nContent-Length: " + body.length + "\r\nCache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.ISO_8859_1));
        out.write(body); out.flush();
    }

    @Override public void onText(WsConn c, String s) {
        for (WsConn o : conns.values()) if (o != c) o.send(s);
        listener.onText(c.id, s);
    }
    @Override public void onClosed(WsConn c) { if (conns.remove(c.id) != null) listener.onLeave(c.id); }
}
