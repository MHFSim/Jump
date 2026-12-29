package at.letsjump.game;
import java.util.*; import java.util.concurrent.*;
public class ClientSim { public static void main(String[] a) throws Exception {
  CountDownLatch done=new CountDownLatch(1); List<String> got=Collections.synchronizedList(new ArrayList<>());
  
  LanClient c=new LanClient(new LanClient.Listener(){ public void onOpen(LanClient c){ System.out.println("offen"); for(int i=0;i<300;i++) c.send("{\"n\":"+i+",\"t\":\"Grüße ä€😀\"}"); } public void onText(LanClient c,String s){ got.add(s); if(got.size()==200) done.countDown(); } public void onClose(LanClient c,String w){ System.out.println("zu: "+w); done.countDown(); } });
  c.connect(a[0],Integer.parseInt(a[1]),null); done.await(8,TimeUnit.SECONDS); System.out.println("erhalten "+got.size()+" erste "+(got.isEmpty()?"-":got.get(0))); c.close(); Thread.sleep(300);
  LanClient d=new LanClient(new LanClient.Listener(){ public void onOpen(LanClient c){} public void onText(LanClient c,String s){} public void onClose(LanClient c,String w){ System.out.println("falscher Port: "+w); } }); d.connect(a[0],47999,null); Thread.sleep(800); } }
