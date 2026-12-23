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

for _ in range(6):
    sp.run(['adb','install','-r','KlarLauncher.apk']); sh('cmd role add-role-holder android.app.role.HOME '+P); time.sleep(3)
    if 'klar' in sh('cmd role get-role-holders android.app.role.HOME'): break
    time.sleep(10)
sh('logcat -c')
key(3,8); shot('01_welcome',0); tap('Los geht’s')




def rec(n):
    sh('am start -n com.android.settings/.Settings',30); time.sleep(4)
    p=sp.Popen(['adb','shell','screenrecord --time-limit 7 --bit-rate 6000000 /sdcard/r.mp4']); time.sleep(2.2); key(3,2); sh('am start -n com.android.settings/.Settings'); p.wait(); time.sleep(1.5)
    sp.run(['adb','pull','/sdcard/r.mp4',f'{O}/{n}.mp4'],capture_output=True); key(3,2)


def measure(n,fn,reps=6):
    sh(f'dumpsys gfxinfo {P} reset'); vals=[];gpu=[];tot=[];det=[]
    for _ in range(reps):
        fn(); x=sh(f'dumpsys gfxinfo {P} framestats'); hd=None
        for l in x.splitlines():
            c=l.strip().rstrip(',').split(',')
            if l.startswith('Flags,'): hd=c; continue
            if hd and len(c)>=len(hd)-1 and c[0].lstrip('-').isdigit():
                r=dict(zip(hd,map(int,c)))
                if r.get('Flags',1)!=0: continue
                vals.append((r['SyncQueued']-r['HandleInputStart'])/1e6); det.append((round((r['SyncQueued']-r['HandleInputStart'])/1e6,1),'Eingabe %.1f Animation %.1f Layout %.1f Zeichnen %.1f'%((r['AnimationStart']-r['HandleInputStart'])/1e6,(r['PerformTraversalsStart']-r['AnimationStart'])/1e6,(r['DrawStart']-r['PerformTraversalsStart'])/1e6,(r['SyncQueued']-r['DrawStart'])/1e6))); tot.append((r['FrameCompleted']-r['SyncStart'])/1e6)
        sh(f'dumpsys gfxinfo {P} reset')
    vals.sort(); k=len(vals); L(f'MESSUNG {n}: Bilder {k}, UI-Arbeit Median {vals[k//2]:.1f} ms, 90% {vals[int(k*.9)]:.1f} ms, max {vals[-1]:.1f} ms' if k else f'MESSUNG {n}: nichts'); L('   langsamste:',sorted(det)[-4:]); tot.sort(); L(f'   Zeichnen (Grafik im Emulator langsam): Median {tot[k//2]:.1f}, 90% {tot[int(k*.9)]:.1f}, max {tot[-1]:.1f} ms') if k else 0
def sweep(): sh('input swipe 850 1800 250 1800 350; sleep 0.9; input swipe 250 1800 850 1800 350; sleep 0.9')
def draw(): sh('input swipe 540 1750 540 900 300; sleep 1.2; input keyevent 4; sleep 1.1')
def all_m(tag): measure(tag+' Seiten wischen',sweep); measure(tag+' App-Liste',draw)

def dismiss():
    for k in range(3):
        p=find('Nicht jetzt')
        if not p: return
        sh(f'input tap {p[0]} {p[1]}'); time.sleep(2)
def scroll(): sw(540,1900,540,900,400); time.sleep(1)
def trace(n,cmd,wait=1.5):
    """zeichnet die Lage der Seite pro Bild auf und sucht Sprünge"""
    sh('setprop log.tag.klar VERBOSE; logcat -c'); sh(cmd,40); time.sleep(wait); v=[]
    for l in sh('logcat -d -s klar:V').splitlines():
        m=re.search(r' T (\d+) (-?[\d.]+)',l)
        if m: v.append((int(m.group(1))/1000,float(m.group(2))))
    sh('setprop log.tag.klar INFO')
    if len(v)<3: L('SPUR',n,'zu wenig',len(v)); return
    d=[b[1]-a[1] for a,b in zip(v,v[1:])]; dt=[b[0]-a[0] for a,b in zip(v,v[1:])]; vor=1 if v[-1][1]>=v[0][1] else -1
    back=min(x*vor for x in d); big=max(x*vor for x in d); L(f'SPUR {n}: {len(v)} Schritte, von {v[0][1]:.0f} bis {v[-1][1]:.0f}, größter Rücksprung {back:.0f} px, größter Schritt {big:.0f} px, längste Pause {max(dt):.0f} ms')
    open(O+f'/spur_{n}.txt','w').write('\n'.join(f'{a-v[0][0]:.1f} {b:.0f}' for a,b in v))
def add(app,name):
    hold(980,1750); time.sleep(2); tap('Widgets',w=3); q=None
    for _ in range(14):
        q=find(app)
        if q and q[1]<2150: break
        sw(540,1900,540,700,350); time.sleep(.8)
    if q: sh(f'input tap {q[0]} {q[1]}'); time.sleep(3)
    n=[z for z in nodes() if '×' in z[0] and name in z[0]]; L(n)
    if n: sh(f'input tap {n[0][1]} {n[0][2]}'); time.sleep(4); tap('CREATE',w=1) or tap('Create',w=1)
def proben(t):
    trace(t+'_langsam','input swipe 950 2000 150 2000 1600'); key(3,2)
    trace(t+'_uhr_stellt_um','(sleep 0.7; cmd alarm set-timezone Asia/Tokyo) & input swipe 950 2000 150 2000 1800; wait',2.5); key(3,2)
    sh('am start -n com.android.settings/.Settings'); time.sleep(4); sh('cmd alarm set-timezone Europe/Vienna'); time.sleep(1)
    trace(t+'_nach_app','input keyevent 3; sleep 1.2; input swipe 950 2000 150 2000 900',2.5); key(3,2)
    measure(t+' Seiten wischen',sweep,10); measure(t+' App-Liste',draw)
def anfang(): dismiss(); shot('02_start',1); proben('1.6')
def sets():
    page('','03_main'); scroll(); shot('04_main2',1)
    for n,p in enumerate(['glass','icons','home','clock','dock','gest']): page(p,f'{10+n}_{p}')
    page('clock','20_x',1); tap('Analog'); shot('20_clock2',1); tap('Klassisch'); page('glass','21_x',1); hold(900,1435); shot('21_dunkler',1.5); key(3,2); shot('22_start_dunkler',1); sh('am force-stop '+P); key(3,6); shot('23_neu1',1); sh('am force-stop '+P); key(3,6); shot('24_neu2',1)
def menus():
    hold(980,1750); shot('30_menue',1.5); key(4,1); p=find('YouTube'); hold(*p); shot('31_popup',1); tap('Bearbeiten',w=2); shot('32_app',1); key(4,1)
    p=find('Ordner Google'); sh(f'input tap {p[0]} {p[1]}'); shot('36_ordner',2); key(4,1); p=find('YouTube'); q=find('Maps'); drag(p[0],p[1],q[0],q[1],'37_auf_maps'); shot('38_neuer_ordner',1.5)
    p=find('Settings'); drag(p[0],p[1],1070,1500); time.sleep(.1); shot('39_rand',1)
def rand():
    p=find('Settings'); sh(f'input motionevent DOWN {p[0]} {p[1]}; sleep 0.9; input motionevent MOVE {p[0]} {p[1]+80}; input motionevent MOVE 700 1500; input motionevent MOVE 1072 1500; sleep 1.6; input motionevent MOVE 560 1500; sleep 0.8; input motionevent UP 560 1500'); shot('40_andere_seite',1.5); L('Seite nach dem Ablegen',[z[0] for z in nodes() if z[0]][:12])
def liste(): sw(540,1700,540,900,300); shot('42_liste',2); x=find('Suchen'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(3); sh('input text cl'); shot('43_suche',2); key(4,1); key(4,1)
def w1(): add('Clock','Analog'); shot('50_einrichten',3); key(4,3); shot('51_abgebrochen',0); tap('Behalten',w=2); shot('52_behalten',1)
def w3(): add('Calendar','schedule'); shot('55_kalender',3)
def groesse():
    p=find('Nothing',False) or find('Dec 24',False); L('Kalender',p)
    if p: hold(p[0],p[1]); time.sleep(1); tap('Größe ändern',w=1.5); shot('56_rahmen',.5); sh('input swipe 540 1000 540 1000 50'); key(4,1); shot('57_nach_zurueck',1)
def schutz():
    sh('locksettings set-pin 1234'); sh(f'am start -n {P}/.Settings --es page hidden'); time.sleep(2.5); tap('Apps auswählen',w=3); tap('Chrome',w=1); tap('Fertig',w=2); tap('Mit Displaysperre schützen',w=2); shot('61_an',1); key(3,1)
    sh(f'am start -n {P}/.Settings --es page hidden'); time.sleep(2.5); tap('Apps auswählen',w=3); L('PIN-Abfrage',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()); sh('input text 1234'); key(66,3); shot('63_offen',1); key(4,1); key(3,1); sh('locksettings clear --old 1234')
def daten(): page('about','80_ueber'); tap('Diagnosedaten kopieren',w=2); open(O+'/diag.txt','w').write('\n'.join(l.split('diag ')[-1] for l in sh('logcat -d -s klar:I').splitlines() if 'diag ' in l))
F=[anfang,sets,menus,rand,liste,w1,w3,groesse,anfang,schutz,daten]
time.sleep(6); key(3,3); tap('Fertig')
for f in F: step(f)
open(O+'/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s 2026 -v 2000',300)[-600:]); key(3,3); shot('90_ende',2)
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -120'))
