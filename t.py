import subprocess as sp,re,time,sys,os
P='app.klar.launcher'; A=sys.argv[1]; O='out/'+A; os.makedirs(O,exist_ok=True)
def sh(c,t=60):
    try: return sp.run(['adb','shell',c],capture_output=True,text=True,timeout=t).stdout
    except Exception as e: return ''
log=open(O+'/log.txt','w')
def L(*a): print(*a,file=log,flush=True)
def shot(n,w=1.5):
    time.sleep(w); open(f'{O}/{n}.png','wb').write(sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
    L(n,sh('pidof '+P).strip(),re.sub(r'.*u0 ','',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()))
def nodes():
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml'); x=sh('cat /sdcard/u.xml'); r=[]
    for m in re.finditer(r'<node [^>]*>',x):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0))); b=list(map(int,re.findall(r'\d+',a.get('bounds','0 0 0 0'))))[:4]; r.append((a.get('text') or a.get('content-desc') or '',(b[0]+b[2])//2,(b[1]+b[3])//2))
    return r
def find(t,exact=True):
    for n,x,y in nodes():
        if (n==t if exact else t in n) and x+y>0: return x,y
    L('NICHT GEFUNDEN',t); return None
def tap(t,exact=True,w=1.5):
    p=find(t,exact)
    if p: sh(f'input tap {p[0]} {p[1]}'); time.sleep(w)
    return p
def hold(x,y): sh(f'input swipe {x} {y} {x} {y} 900')
def sw(*a): sh('input swipe '+' '.join(map(str,a)))
def key(n,w=1): sh(f'input keyevent {n}'); time.sleep(w)
def page(p,n,w=2.5): sh(f'am start -n {P}/.Settings'+(f' --es page {p}' if p else '')); shot(n,w)
def drag(a,b,c,d,n=None):
    sh(f'input motionevent DOWN {a} {b}; sleep 0.9; input motionevent MOVE {a} {b+60}; input motionevent MOVE {(a+c)//2} {(b+d)//2}; input motionevent MOVE {c} {d}; sleep 0.4; input motionevent MOVE {c} {d}')
    if n: shot(n,.2)
    sh(f'input motionevent UP {c} {d}'); time.sleep(1)
def step(f):
    try: f()
    except Exception as e: L('FEHLER',f.__name__,repr(e))
    key(4,.6); key(3,1); key(3,1)
sp.run(['adb','install','alt.apk' if sys.argv[1]=='34' else 'KlarLauncher.apk']); sh('cmd role add-role-holder android.app.role.HOME '+P); sh('logcat -c')
key(3,8); shot('01_welcome',0); tap('Los geht’s')




def rec(n):
    sh('am start -n com.android.settings/.Settings',30); time.sleep(4)
    p=sp.Popen(['adb','shell','screenrecord --time-limit 7 --bit-rate 6000000 /sdcard/r.mp4']); time.sleep(2.2); key(3,2); sh('am start -n com.android.settings/.Settings'); p.wait(); time.sleep(1.5)
    sp.run(['adb','pull','/sdcard/r.mp4',f'{O}/{n}.mp4'],capture_output=True); key(3,2)

def rec2(n,act):
    p=sp.Popen(['adb','shell','screenrecord --time-limit 9 --bit-rate 8000000 /sdcard/r.mp4']); time.sleep(2.5); act(); p.wait(); time.sleep(1.5); sp.run(['adb','pull','/sdcard/r.mp4',f'{O}/{n}.mp4'],capture_output=True)
def scroll(n=1):
    for _ in range(n): sw(540,1900,540,800,500); time.sleep(1)
def setmain(): page('','02_main'); page('tour','03_tour'); scroll(); shot('04_tour2',1); scroll(); shot('05_tour3',1); scroll(); shot('06_tour4',1)
def gest(): page('gest','07_gest'); tap('Doppeltippen',w=3); shot('08_wahl',1); scroll(); shot('09_wahl2',1); tap('Klar-Zentrale') or tap('Suche öffnen'); shot('10_gest2',1)
def vis(): page('icons','11_icons'); page('home','12_home'); scroll(2); shot('13_home2',1); page('dock','14_dock'); page('drawer','15_drawer'); page('folder','16_folder'); page('glass','17_x'); scroll(2); shot('18_ton',1)
def zentrale(): sh('input tap 800 2000; sleep 0.06; input tap 800 2000'); shot('19_zentrale',3); tap('Timer') 
def widg():
    hold(540,1950); shot('20_menue',2); tap('Widgets'); shot('21_galerie',3); scroll(); shot('22_galerie2',1); scroll(); shot('23_galerie3',1)
def wpage():
    hold(540,1950); time.sleep(2); tap('Widgets',w=3); tap('Fertige Widget-Seite anlegen'); shot('24_seite',3); p=find('Schalter'); 
    if p: sh(f'input tap 160 {p[1]}'); shot('25_licht',2)
def todo():
    hold(540,1950); time.sleep(2); tap('Widgets',w=3); sw(540,1900,540,1100,600); time.sleep(1); tap('Aufgaben',w=3); shot('26_todo',1); p=find('Aufgaben')
    if p: sh(f'input tap {p[0]+140} {p[1]}'); time.sleep(2); sh('input text Milch'); shot('27_eingabe',1); tap('Speichern',w=2); shot('28_todo2',1)
def undo(): hold(540,2010); time.sleep(2); tap('Seite aufräumen'); hold(540,2010); time.sleep(2); tap('Rückgängig'); shot('29_undo',1)
def calc(): sw(540,1700,540,900,300); time.sleep(2); x=find('Suchen'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(3); sh("input text '12*3+4,5'"); shot('30_rechnen',2)
def swipe():
    p=find('YouTube'); hold(*p); time.sleep(1); tap('Name, Icon, Kategorie',w=2); shot('31_edit',1); tap('Wisch-Start',w=3); tap('Clock',w=3); shot('32_chev',1); p=find('YouTube'); sw(p[0],p[1],p[0],p[1]-500,200); shot('33_wisch',4)
def lockit():
    sh('locksettings set-pin 1234'); p=find('Maps'); hold(*p); time.sleep(1); tap('Name, Icon, Kategorie',w=2); tap('Mit Sperre öffnen',w=2); p=find('Maps'); sh(f'input tap {p[0]} {p[1]}'); shot('34_sperre',4); sh('input text 1234'); key(66,5); shot('35_offen',1); sh('locksettings clear --old 1234')
def openapp(): p=find('Settings'); L('settings',p); sh(f'input tap {p[0]} {p[1]}')
def trans():
    openapp(); time.sleep(5); rec2('r_home',lambda:key(3,1)); openapp(); time.sleep(4); rec2('r_back',lambda:key(4,1))
def old(): # Update von 1.1: Frage nach nahtlosem Wechsel, dann Neuigkeiten
    pass

def tidy(): hold(980,1750); time.sleep(2); shot('60_menue',0); tap('Seite aufräumen',w=2); hold(980,1750); time.sleep(2); tap('Rückgängig',w=2); shot('61_undo',1)
def upgrade():
    sw(540,1700,540,900,300); time.sleep(2); key(3,1)
    r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout,r.stderr); time.sleep(3); key(3,8); shot('70_nach_update',0); tap('Angleichen',w=7); shot('71_danach',0)
    if not find('Widget-Seite anlegen'): sh('am force-stop '+P); key(3,8)
    shot('72_neu',1); tap('Widget-Seite anlegen',w=4); shot('73_seite',1); sh('am force-stop '+P); key(3,7); shot('74_neustart',0)
F=[setmain,gest,widg,tidy,wpage]
if A=='34': F=[upgrade,trans]
time.sleep(5); key(3,3)
for f in F: step(f)
open(O+'/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s 77 -v 1500',220)[-600:]); key(3,3); shot('90_ende',2)
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -200'))
