"""Test auf dem simulierten Android-Handy: App als Gastgeber (Browser tritt bei) und als Mitspieler."""
import subprocess,json,time,urllib.request,threading,queue,sys,websocket
from playwright.sync_api import sync_playwright
ok=True
def sh(c,t=90):return subprocess.run(c,shell=True,capture_output=True,text=True,timeout=t).stdout.strip()
def log(*a):
    s=' '.join(str(x) for x in a);print(s,flush=True);open('bilder/log.txt','a').write(s+'\n')
def soll(n,b,extra=''):
    global ok;ok=ok and bool(b);log('OK  ' if b else 'FEHLER',n,extra)
def bis(x,sek=25):
    t=time.time()
    while time.time()-t<sek:
        if A.e(x):return round(time.time()-t+.1,1)
        time.sleep(.4)
    return 0
def bild(n):subprocess.run(f'adb exec-out screencap -p > bilder/{n}.png',shell=True,timeout=60)
P='at.boinkies.game.brutal';ACT=P+'/at.boinkies.game.MainActivity'
sh('adb install -r android/app/build/outputs/apk/debug/app-debug.apk',240);sh('adb shell settings put secure immersive_mode_confirmations confirmed');sh('adb logcat -c');log(sh(f'adb shell am start -W -n {ACT}'));time.sleep(1.2);bild('1-start');time.sleep(7)
pid=sh(f'adb shell pidof {P}');sh(f'adb forward tcp:9333 localabstract:webview_devtools_remote_{pid}');sh('adb forward tcp:48800 tcp:47800')
class Seite:
    def __init__(s):
        t=[x for x in json.load(urllib.request.urlopen('http://127.0.0.1:9333/json')) if x['type']=='page'][0];log(t['url']);s.w=websocket.create_connection(t['webSocketDebuggerUrl'],suppress_origin=True,timeout=40);s.n=0;s.err=[];s.c('Runtime.enable')
    def c(s,m,**p):
        s.n+=1;s.w.send(json.dumps({'id':s.n,'method':m,'params':p}))
        while True:
            r=json.loads(s.w.recv())
            if r.get('method')=='Runtime.exceptionThrown':s.err.append(json.dumps(r['params'])[:500])
            if r.get('id')==s.n:return r.get('result',r)
    def e(s,x):
        r=s.c('Runtime.evaluate',expression=x,returnByValue=True);return r['result'].get('value') if 'result' in r else r
try:
    A=Seite();log('WebView',A.e('navigator.userAgent'));A.e("window.F=0;const _l=lanEv;window.lanEv=a=>{for(const e of a)if(e[0]==='f')window.F++;_l(a)};store.set('hh0',1);store.set('hh1',1);store.set('hh2',1);0")
    soll('Brücke zur App',A.e('!!LANB'));bild('2-menue')
    soll('Start auf Englisch',A.e("LANG==='en'&&$('#go').textContent==='PLAY'"));A.e("$('[data-l=de]').click()");time.sleep(2);soll('Wechsel auf Deutsch',bis("LANG==='de'&&$('#go').textContent==='SPIELEN'"),A.e("LANG+' '+location.href+' '+localStorage.getItem('lang')"));bild('2-deutsch');A.e("$('[data-l=en]').click()");time.sleep(2);soll('zurück auf Englisch',bis("LANG==='en'&&$('#go').textContent==='PLAY'"));time.sleep(3);A.e("window.F=0;const _l2=lanEv;window.lanEv=a=>{for(const e of a)if(e[0]==='f')window.F++;_l2(a)};0")
    # allein gegen Computergegner, mit echten Fingertipps
    A.e("setGame(1);$('#go').click()");bis('!waitGo&&now>roundStart+4',60);r=A.e("JSON.stringify({p:playing,n:others.size,m:[...others.values()].map(o=>o.name+' '+Math.round(o.rx/10)),e:''+(window.botErr||'')})");soll('Computergegner laufen',json.loads(r)['n']==3 and max(int(x.split()[-1]) for x in json.loads(r)['m'])>16,r);bild('3-renn')
    fps=A.e("window.fc=0;(function z(){fc++;requestAnimationFrame(z)})();0");time.sleep(5);log('Bilder je Sekunde (Simulation, ohne Grafikkarte):',(A.e('fc') or 0)/5)
    sh('adb shell input keyevent BACK');soll('Zurück-Taste öffnet Pause',bis("$('#pause').classList.contains('open')&&playing",12));bild('4-pause');A.e('leaveGame()')
    # CHAOS PUR brutal: Bausteine, Mauer, Horde, Endgegner
    soll('Wucht-Modul läuft',bis("window.WUCHT&&WUCHT.ok&&WUCHT.gl&&WUCHT.phys",30),A.e("JSON.stringify([!!window.WUCHT,WUCHT.ok,WUCHT.gl,WUCHT.phys,WUCHT.fehler])"))
    A.e("setGame(2);setMode(71);botN=2;$('#go').click()");bis('!waitGo&&now>roundStart+1',60)
    A.e("window.zu=setInterval(()=>{if(playing&&RUN&&(me.hoN||me.boIn||rChunk(Math.floor((me.x+60)/600)).wall.some(q=>!q.q&&q.x-me.x<110&&q.x>me.x)))act('punch')},180);me.x=me.safeX=560;me.spT=now+99;0");time.sleep(3);bild('8-mauer')
    A.e("me.x=me.safeX=1190;me.y=rH(1190);0");time.sleep(3);bild('9-horde');A.e("me.x=me.safeX=RL.len-640;me.y=0;0");time.sleep(2);bild('10-boss');log('Wucht',A.e("JSON.stringify([WUCHT.zahl(),WUCHT.ms,!!WUCHT.direkt,boOn()&&boOn().hp])"))
    A.e("boSchlag(boOn(),99);0");time.sleep(.5);bild('11-zerfetzt');time.sleep(5);soll('nach dem Endgegner geht es weiter',A.e("me.sg>=1"),A.e("me.sg"));bild('12-huepf');A.e("clearInterval(zu);leaveGame()");time.sleep(1)
    # Gastgeber
    log('Adresse',A.e('LANB.ip()'));A.e("setGame(2);setMode(71);botF=false;$('#hostGo').click()");time.sleep(2);soll('Spiel geöffnet',A.e("Net.kind==='host'"),A.e("Net.ip+':'+Net.port+' '+$('#toast').textContent"));bild('5-einladen');A.e('invite(false)')
    f0=A.e('F');time.sleep(5);soll('Suche im WLAN findet das Spiel',A.e('F')>f0,A.e('F'))
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(viewport={'width':390,'height':844},has_touch=True) if False else b.new_context(viewport={'width':390,'height':844},has_touch=True).new_page();ge=[];g.on('pageerror',lambda e:ge.append(str(e)));g.goto('http://127.0.0.1:48800/');g.fill('#name','Gast');g.wait_for_selector('.sv',timeout=15000);g.wait_for_timeout(1800);g.tap('.sv',force=True);g.wait_for_timeout(3000)
        soll('Browser-Gast ist im Spiel',g.evaluate("playing&&Net.kind==='guest'"));soll('App sieht den Gast',A.e("[...others.values()].some(o=>o.name==='Gast')"));A.e('adminStart()');time.sleep(8)
        x=[g.evaluate("[...others.values()][0].rx|0"),A.e("me.x|0")];soll('Beide im selben Rennen',A.e("!waitGo")and g.evaluate("!waitGo")and abs(x[0]-x[1])<250,x);bild('6-gastgeber');g.screenshot(path='bilder/6-gast.png')
        g.evaluate("leaveGame()");time.sleep(1.5);soll('Gast weg',A.e("others.size")==0);A.e("Net.close();leaveGame()");soll('keine Fehler beim Gast',not ge,ge);b.close()
    # Mitspieler: der Rechner ist Gastgeber
    h=subprocess.Popen(['java','-cp','test/out','at.boinkies.game.HostSim','index.html'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1);q=queue.Queue();threading.Thread(target=lambda:[q.put(l) for l in h.stdout],daemon=True).start();port=int(q.get(timeout=5).split()[1])
    A.e(f"Net.join('10.0.2.2',{port});0");t0=time.time();n=0
    while time.time()-t0<9:
        while not q.empty():
            l=q.get()
            if l[0]=='T':
                m=json.loads(l.split(' ',2)[2]);n+=1
                if m['t']=='hi':h.stdin.write('S '+json.dumps({'t':'ok','to':m['f'],'v':2,'sd':7,'md':31})+'\n')
        h.stdin.write('S '+json.dumps({'t':'s','f':'hh','x':200,'y':0,'vx':0,'vy':0,'fc':1,'e':0,'n':'Testhost','k':3,'c':2,'md':31,'rd':1,'rt':0,'wg':1,'ad':1,'p':1,'tm':int(time.time()*1000)})+'\n');h.stdin.flush();time.sleep(.075)
    soll('App tritt einem Spiel bei',A.e("playing&&Net.kind==='guest'&&[...others.values()].some(o=>o.name==='Testhost')"),f'{n} Nachrichten');bild('7-mitspieler');h.kill();time.sleep(16);soll('Gastgeber weg: zurück im Menü',A.e("!playing&&!Net.kind"),A.e("$('#toast').textContent"));bild('8-ende')
    # App in den Hintergrund und zurück
    A.e("setGame(0);$('#go').click()");time.sleep(7);sh('adb shell input keyevent HOME');time.sleep(3);sh(f'adb shell am start -n {ACT}');time.sleep(3);soll('nach Pause im Hintergrund noch da',A.e("playing&&$('#pause').classList.contains('open')"));A.e("pauseOn(false)");time.sleep(6);bild('9-huepf')
    soll('keine Skriptfehler',not A.err,A.err);A.e('leaveGame()');time.sleep(2);log('lanBack im Menü:',A.e('lanBack()'));sh('adb shell input keyevent BACK');z=''
    for _ in range(20):
        time.sleep(.6);z=sh('adb shell dumpsys activity activities | grep -iE "topResumed|mResumedActivity"')
        if P not in z:break
    soll('Zurück im Menü schließt die App',P not in z,z[:200])
except Exception as e:
    import traceback;ok=False;log(traceback.format_exc());bild('x-fehler')
open('bilder/logcat.txt','w').write(sh(f"adb logcat -d | grep -iE 'AndroidRuntime|chromium|{P}|StrictMode' | tail -200"))
sys.exit(0 if ok else 1)
