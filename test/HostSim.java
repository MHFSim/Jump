package at.letsjump.game;
import java.nio.file.*; import java.util.*; import java.io.*;
/** Prüfstand am PC: derselbe Server-Code wie am Handy. Eingabe/Ausgabe über stdin/stdout. */
public class HostSim {
  public static void main(String[] a) throws Exception {
    byte[] page = Files.readAllBytes(Paths.get(a[0]));
    final PrintStream o = new PrintStream(new FileOutputStream(FileDescriptor.out), true, "UTF-8");
    LanServer s = new LanServer(page, new LanServer.Listener(){ public void onJoin(int c){ synchronized(o){o.println("J "+c);} } public void onText(int c,String t){ synchronized(o){o.println("T "+c+" "+t);} } public void onLeave(int c){ synchronized(o){o.println("L "+c);} } });
    int p = s.start(); LanFinder f = new LanFinder(); f.answer(s); o.println("P "+p+" "+LanFinder.myIp());
    BufferedReader r = new BufferedReader(new InputStreamReader(System.in,"UTF-8")); String l;
    while((l=r.readLine())!=null){ if(l.startsWith("I ")) s.setInfo(l.substring(2)); else if(l.startsWith("S ")) s.send(l.substring(2)); else if(l.equals("Q")) break; }
    s.stop(); f.stopAnswer(); }
}
