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

def cold(tag):
    v=[]
    for _ in range(7):
        sh('am force-stop '+P); time.sleep(1.5); x=sh(f'am start -W -a android.intent.action.MAIN -c android.intent.category.HOME'); m=re.search(r'TotalTime: (\d+)',x); v.append(int(m.group(1)) if m else -1); time.sleep(2.5)
    v.sort(); L(f'KALTSTART {tag}:',v,'Median',v[len(v)//2],'ms'); L(sh(f'dumpsys meminfo {P} | grep -E "TOTAL PSS"').strip()[:60])
def upd():
    cold('1.3'); all_m('1.3'); r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout); time.sleep(3); key(3,6); shot('09_frage',0); tap('Nicht jetzt'); key(3,3); cold('1.5'); all_m('1.5')
def pages_():
    p=sp.Popen(['adb','shell','input swipe 950 1800 150 1800 2500']); time.sleep(1.3); shot('10_mitten',0); p.wait(); time.sleep(1); key(3,1)
    sw(540,1800,540,900,300); shot('11_liste',2); x=find('Suchen'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(4); sh('input text cl'); shot('12_suche',4); key(66,4); shot('13_enter',0); key(3,2)
def quick(): sh('am force-stop '+P); time.sleep(1); sh('am start -a android.intent.action.MAIN -c android.intent.category.HOME'); shot('14_kaltstart',.6); shot('15_kaltstart2',1.5)
def sets():
    for p in ['','looks','tour','icons','home','dock','drawer','folder','gest','hidden','backup','about']: page(p,'2_'+(p or 'main'),2)
    page('','2_main',2); scroll(); shot('2_main2',1)
def menus():
    hold(980,1750); shot('30_menue',2); tap('Widgets',w=3); shot('31_widgets',1); key(4,1)
    p=find('YouTube'); hold(*p); shot('32_app',1.5); tap('Bearbeiten',w=2); shot('33_edit',1); key(4,1); key(4,1)
    p=find('Maps'); hold(*p); time.sleep(1); tap('Ausblenden'); shot('34_aus',1); page('hidden','35_hidden',2); key(3,1)
    page('glass','36_glas',2); scroll(); shot('37_glas2',1)
def dragt():
    p=find('YouTube'); drag(p[0],p[1],540,1900,'38_ziehen'); shot('39_unten',1.5)
F=[pages_,quick,sets,menus,dragt]
time.sleep(5); key(3,3)
if A=='34': step(upd); F=[pages_,quick,dragt]
for f in F: step(f)
open(O+'/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s 555 -v 2000',240)[-600:]); key(3,3); shot('90_ende',2)
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -200'))
