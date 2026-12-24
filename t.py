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
    sp.run(['adb','install','-r','alt.apk' if A=='34' else 'KlarLauncher.apk']); sh('cmd role add-role-holder android.app.role.HOME '+P); time.sleep(3)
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
def welche():
    x=[z for z in nodes() if z[0] in ('Schalter','Uhr und Datum')]; return x[0][0] if x else '?'
def rand(t):
    L('Navigation',sh('settings get secure navigation_mode').strip(),'Ausschluss',sh('dumpsys window displays | grep -i -m3 exclusion').strip()[:300])
    key(3,2); sh('input swipe 1076 1900 300 1900 260'); time.sleep(2.5); L('RAND',t,'vom rechten Rand:',welche()); shot(t+'_rand',.5); key(3,2.5)
    sh('input swipe 900 1900 250 1900 260'); time.sleep(2.5); L('RAND',t,'aus der Mitte:',welche()); sh('input swipe 4 1900 800 1900 260'); time.sleep(2.5); L('RAND',t,'zurück vom linken Rand:',welche()); key(3,2)
def liste_zurueck():
    sw(540,1700,540,900,300); time.sleep(2); a=find('Kommunikation'); sh('input swipe 1076 1300 500 1300 260'); time.sleep(2); b=find('Kommunikation'); L('Liste offen',bool(a),'nach Zurück-Geste vom Rand noch offen',bool(b)); key(3,2)
    p=find('Ordner Google'); sh(f'input tap {p[0]} {p[1]}'); time.sleep(2); a=find('Gmail'); sh('input swipe 1076 1300 500 1300 260'); time.sleep(2); L('Ordner offen',bool(a),'nach Zurück-Geste noch offen',bool(find('Gmail'))); key(3,2)
def alt(): dismiss(); rand('alt'); r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout); time.sleep(3); key(3,8); dismiss()
def neu(): dismiss(); rand('neu')
def seiten():
    for k in range(2): hold(980,1750); time.sleep(2); tap('Widgets',w=3); tap('Widget-Seite hinzufügen',w=4); key(3,2)
    for k in range(3): trace(f'doppelt{k}','input swipe 900 2000 300 2000 80; input swipe 900 2000 300 2000 80',2); key(3,2)
    trace('halb','input swipe 900 2000 440 2000 1500',2); key(3,2)
    sh('settings put system accelerometer_rotation 0'); sh('settings put global animator_duration_scale 0'); time.sleep(1); sh('am start -n com.android.settings/.Settings'); time.sleep(3); key(3,3); trace('ohne_animation','input swipe 900 2000 300 2000 200',1.5); shot('30_ohne_animation',.5); sh('settings put global animator_duration_scale 1'); key(3,2)
def proben2(): proben('1.6.1')
def daten(): page('about','80_ueber'); tap('Diagnosedaten kopieren',w=2); open(O+'/diag.txt','w').write('\n'.join(l.split('diag ')[-1] for l in sh('logcat -d -s klar:I').splitlines() if 'diag ' in l))
def bilder():
    page('','40_main'); page('glass','41_glas'); page('clock','42_uhr'); key(3,2); hold(980,1750); time.sleep(2); tap('Widgets',w=3); shot('43_widgets',1); key(4,1); add('Clock','Analog'); time.sleep(2); key(4,3); shot('44_widget',0); tap('Behalten',w=2); shot('45_start',1)
    p=find('YouTube'); hold(*p); shot('46_popup',1); key(4,1); sw(540,1700,540,900,300); shot('47_liste',2); key(4,2)
def seiten2():
    for k in range(4): trace(f'doppelt{k}','input swipe 900 2000 300 2000 80; input swipe 900 2000 300 2000 80',2); key(3,2)
    trace('kurz','input swipe 700 2000 560 2000 90',2); key(3,2); trace('winzig','input swipe 700 2000 640 2000 90',2); key(3,2)
def affe(n,seed,anz):
    x=sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s {seed} -v {anz}',420); open(O+f'/monkey{n}.txt','w').write(x[-900:]); L('AFFE',n,'fertig' if 'Monkey finished' in x else 'ABGEBROCHEN'); key(3,3)
def einst():
    page('looks','63_looks'); sh('input tap 800 1100'); shot('64_design',3); key(3,2); shot('65_start_tageszeit',1.5); page('looks','66_x',1); sh('input tap 260 1800'); time.sleep(2.5); key(3,2); shot('67_start_alpen',1.5); page('looks','68_x',1); sh('input tap 260 1100'); time.sleep(2.5); key(3,2); shot('69_start_klar',1.5)
    page('glass','60_glas'); p=find('Gletscher'); L('Gletscher',p); sh('input tap 1000 1050'); shot('61_glas_neu',3); key(3,2); shot('62_start_neu',1.5); sh('am force-stop '+P); key(3,6); dismiss(); shot('62b_neustart',1); page('glass','60_x',1); tap('Morgenlicht',w=3)
def wischen():
    for k in range(3): trace(f'doppelt{k}','input swipe 900 2000 300 2000 80; input swipe 900 2000 300 2000 80',2); key(3,2)
    proben('1.6.1')
def widg(): add('Clock','Analog'); time.sleep(2); key(4,3); tap('Behalten',w=2); shot('45_start',1); hold(640,1500); shot('46_menue',1); key(4,1); drag(640,1500,640,1800); shot('47_verschoben',1.5)
def zwei():
    for k in range(2): hold(980,1750); time.sleep(2); tap('Widgets',w=3); tap('Widget-Seite hinzufügen',w=4); key(3,2)
time.sleep(5); key(3,3); tap('Fertig'); dismiss()
if A=='34': r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout); time.sleep(3); key(3,8); dismiss()
for f in [einst,widg,zwei,wischen]: step(f)
page('about','70_ueber'); affe(1,8,1500); page('looks','72_looks'); affe(3,21,1500); affe(4,2026,1500); shot('90_ende',2)
open(O+'/dauer.txt','w').write(sh('logcat -d -s klar:D | grep -E "Seite|Hintergrund"'))
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -120'))
