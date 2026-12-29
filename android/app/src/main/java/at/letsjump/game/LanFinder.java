package at.letsjump.game;

import java.io.IOException;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.InterfaceAddress;
import java.net.NetworkInterface;
import java.net.SocketException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Offene Spiele im WLAN finden: Sucher rufen „Wer ist da?", Gastgeber antworten direkt. */
final class LanFinder {
    interface Listener { void onFound(String ip, String info); }
    static final int UDP = 47790;
    private static final byte[] ASK = "LETSJUMP?1".getBytes(StandardCharsets.US_ASCII);
    private static final String ANS = "LETSJUMP!1";

    private DatagramSocket answer, search;

    /** Gastgeber: antwortet auf Suchrufe mit den aktuellen Spieldaten. */
    synchronized void answer(LanServer srv) {
        stopAnswer();
        try {
            DatagramSocket s = new DatagramSocket(null); s.setReuseAddress(true); s.bind(new InetSocketAddress(UDP)); answer = s;
            thread("lan-answer", () -> {
                byte[] buf = new byte[64];
                while (!s.isClosed()) {
                    try {
                        DatagramPacket p = new DatagramPacket(buf, buf.length); s.receive(p);
                        if (!eq(p, ASK)) continue;
                        byte[] a = (ANS + srv.info()).getBytes(StandardCharsets.UTF_8);
                        s.send(new DatagramPacket(a, a.length, p.getSocketAddress()));
                    } catch (IOException e) { if (s.isClosed()) return; pause(200); }
                }
            });
        } catch (SocketException e) { answer = null; }
    }
    synchronized void stopAnswer() { if (answer != null) { answer.close(); answer = null; } }

    /** Sucher: ruft alle 1,5 Sekunden ins WLAN. */
    synchronized void search(Listener l) {
        if (search != null) return;
        try {
            DatagramSocket s = new DatagramSocket(); s.setBroadcast(true); search = s;
            thread("lan-ask", () -> { while (!s.isClosed()) { for (InetAddress a : broadcasts()) try { s.send(new DatagramPacket(ASK, ASK.length, a, UDP)); } catch (IOException e) { /* Netz ohne Rundruf */ } pause(1500); } });
            thread("lan-hear", () -> {
                byte[] buf = new byte[1500];
                while (!s.isClosed()) {
                    try {
                        DatagramPacket p = new DatagramPacket(buf, buf.length); s.receive(p);
                        String t = new String(p.getData(), 0, p.getLength(), StandardCharsets.UTF_8);
                        if (t.startsWith(ANS)) l.onFound(p.getAddress().getHostAddress(), t.substring(ANS.length()));
                    } catch (IOException e) { if (s.isClosed()) return; pause(200); }
                }
            });
        } catch (SocketException e) { search = null; }
    }
    synchronized void stopSearch() { if (search != null) { search.close(); search = null; } }

    private static boolean eq(DatagramPacket p, byte[] b) { if (p.getLength() != b.length) return false; for (int i = 0; i < b.length; i++) if (p.getData()[i] != b[i]) return false; return true; }
    private static void pause(int ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { /* weiter */ } }
    private static void thread(String n, Runnable r) { Thread t = new Thread(r, n); t.setDaemon(true); t.start(); }

    static List<InterfaceAddress> addresses() {
        List<InterfaceAddress> a = new ArrayList<>();
        try {
            for (NetworkInterface n : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (!n.isUp() || n.isLoopback() || n.isPointToPoint()) continue;
                String nm = n.getName();
                if (nm.startsWith("rmnet") || nm.startsWith("ccmni") || nm.startsWith("tun") || nm.startsWith("dummy")) continue;   // Mobilfunk, VPN
                for (InterfaceAddress i : n.getInterfaceAddresses())
                    if (i.getAddress() instanceof Inet4Address && i.getAddress().isSiteLocalAddress()) a.add(i);
            }
        } catch (SocketException e) { /* kein Netz */ }
        return a;
    }
    static List<InetAddress> broadcasts() { List<InetAddress> b = new ArrayList<>(); for (InterfaceAddress i : addresses()) if (i.getBroadcast() != null) b.add(i.getBroadcast()); return b; }
    /** Eigene Adresse im WLAN oder Hotspot, sonst "". */
    static String myIp() { List<InterfaceAddress> a = addresses(); return a.isEmpty() ? "" : a.get(0).getAddress().getHostAddress(); }
}
