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


def measure(n,fn,reps=6):
    sh(f'dumpsys gfxinfo {P} reset'); vals=[];gpu=[];tot=[]
    for _ in range(reps):
        fn(); x=sh(f'dumpsys gfxinfo {P} framestats'); hd=None
        for l in x.splitlines():
            c=l.strip().rstrip(',').split(',')
            if l.startswith('Flags,'): hd=c; continue
            if hd and len(c)>=len(hd)-1 and c[0].lstrip('-').isdigit():
                r=dict(zip(hd,map(int,c)))
                if r.get('Flags',1)!=0: continue
                vals.append((r['SyncQueued']-r['HandleInputStart'])/1e6); tot.append(r['IntendedVsync'])
        sh(f'dumpsys gfxinfo {P} reset')
    vals.sort(); k=len(vals); L(f'MESSUNG {n}: Bilder {k}, UI-Arbeit Median {vals[k//2]:.1f} ms, 90% {vals[int(k*.9)]:.1f} ms, max {vals[-1]:.1f} ms' if k else f'MESSUNG {n}: nichts')
def sweep(): sh('input swipe 850 1800 250 1800 350; sleep 0.9; input swipe 250 1800 850 1800 350; sleep 0.9')
def draw(): sh('input swipe 540 1750 540 900 300; sleep 1.2; input keyevent 4; sleep 1.1')
def all_m(tag): measure(tag+' Seiten wischen',sweep); measure(tag+' App-Liste',draw)
def upd():
    all_m('1.3'); r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout); time.sleep(3); key(3,6); key(3,3); all_m('1.4')
def pages_():
    shot('10_start',1); sw(850,1800,250,1800,250); shot('11_seite2',1.5); key(3,2); shot('12_zurueck',.5)
    p=sp.Popen(['adb','shell','input swipe 950 1800 150 1800 2500']); time.sleep(1.3); shot('13_mitten',0); p.wait(); time.sleep(1); key(3,1)
    p=sp.Popen(['adb','shell','input swipe 540 1800 540 900 2500']); time.sleep(1.3); shot('14_liste_halb',0); p.wait(); shot('15_liste',1.5); x=find('Suchen'); L('suchen',x); sh(f'input tap {x[0]} {x[1]}'); time.sleep(3); sh('input text cl'); shot('16_suche',2); key(4,1); key(4,1); key(4,1); shot('17_zu',1)
    L('Liste zu, sichtbar:', [q[0] for q in nodes() if q[0]][:14])
def add(app,name):
    hold(980,1950); time.sleep(2); tap('Widgets',w=3); 
    for _ in range(12):
        q=find(app)
        if q and q[1]<2150: break
        sw(540,1900,540,700,350); time.sleep(.8)
    if q: sh(f'input tap {q[0]} {q[1]}'); time.sleep(3)
    n=[z for z in nodes() if '×' in z[0] and name in z[0]]; L(n)
    if n: sh(f'input tap {n[0][1]} {n[0][2]}'); time.sleep(4); tap('CREATE',w=1) or tap('Create',w=1)
def w1(): add('5 Widgets','Analog'); shot('20_einrichten',3); key(4,3); shot('21_abgebrochen',0); tap('Trotzdem anbringen',w=4); shot('22_angebracht',1)
def w2(): add('5 Widgets','Digital'); key(4,3); shot('23_sofort_ab',1)
def w3(): add('2 Widgets','schedule'); shot('24_kalender',3)
def w4():
    p=find('Calendar schedule') or find('Analog'); 
    if p: hold(p[0],p[1]); shot('25_menue',1)
F=[pages_,w1,w2,w3,w4]
time.sleep(5); key(3,3)
if A=='34': step(upd)
for f in F: step(f)
open(O+'/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s 123 -v 1800',220)[-600:]); key(3,3); shot('90_ende',2)
open(O+'/wlog.txt','w').write(sh('logcat -d | grep "widget:" | tail -80'))
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -200'))
