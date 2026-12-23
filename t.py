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
    sp.run(['adb','install','-r','alt.apk' if sys.argv[1]=='34' else 'KlarLauncher.apk']); sh('cmd role add-role-holder android.app.role.HOME '+P); time.sleep(3)
    if 'klar' in sh('cmd role get-role-holders android.app.role.HOME'): break
    time.sleep(10)
sh('logcat -c')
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

def dismiss():
    for k in range(3):
        p=find('Nicht jetzt')
        if not p: return
        sh(f'input tap {p[0]} {p[1]}'); time.sleep(2)
def scroll(): sw(540,1900,540,900,400); time.sleep(1)
def spots(): return sh('logcat -d | grep -c "log: Startbildschirm"').strip()
def upd():
    dismiss(); measure('1.5 Seiten wischen',sweep); r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout); time.sleep(3); key(3,8); shot('01_nach_update',0); p=find('Angleichen'); L('Frage',p)
    if p: sh(f'input tap {p[0]} {p[1]}'); time.sleep(6)
    L('Hintergrund', sh('dumpsys wallpaper | grep -E "mWallpaperId|User 0|mId=" | head -6'))
def start(): sh('am force-stop '+P); key(3,7); dismiss(); shot('02_start',1); measure('1.6 Seiten wischen',sweep); measure('1.6 App-Liste',draw)
def sets():
    page('','03_main'); scroll(); shot('04_main2',1)
    for n,p in enumerate(['tour','looks','glass','icons','home','clock','dock','drawer','folder','gest','hidden','backup','about']): page(p,f'{10+n}_{p}')
    page('glass','24_x',1); scroll(); shot('25_glass2',1); page('home','26_x',1); scroll(); shot('27_home2',1); page('clock','28_x',1); tap('Analog'); shot('28_clock2',1); tap('Klassisch')
def menus():
    hold(980,1750); shot('30_menue',1.5); key(4,1); p=find('YouTube'); hold(*p); shot('31_popup',1); tap('Bearbeiten',w=2); shot('32_app',1); tap('Kategorie',w=2); shot('33_kategorie',.5); key(4,1); key(4,1)
    hold(980,1750); time.sleep(1.5); tap('Widgets',w=3); shot('34_widgets',1); scroll(); shot('35_widgets2',1); key(4,1)
    p=find('Ordner Google'); sh(f'input tap {p[0]} {p[1]}'); shot('36_ordner',2); key(4,1); p=find('YouTube'); drag(p[0],p[1],280,200,'37_ziehen'); shot('38_danach',1)
def liste(): sw(540,1700,540,900,300); shot('40_liste',2); scroll(); shot('41_liste2',.5); x=find('Suchen'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(3); sh('input text cl'); shot('42_suche',2); key(4,1); key(4,1)
def add(app,name):
    hold(980,1750); time.sleep(2); tap('Widgets',w=3); q=None
    for _ in range(14):
        q=find(app)
        if q and q[1]<2150: break
        sw(540,1900,540,700,350); time.sleep(.8)
    if q: sh(f'input tap {q[0]} {q[1]}'); time.sleep(3)
    n=[z for z in nodes() if '×' in z[0] and name in z[0]]; L(n)
    if n: sh(f'input tap {n[0][1]} {n[0][2]}'); time.sleep(4); tap('CREATE',w=1) or tap('Create',w=1)
def w1(): add('Clock','Analog'); shot('50_einrichten',3); key(4,3); shot('51_abgebrochen',0); tap('Behalten',w=2); shot('52_behalten',1)
def w2(): add('Clock','Digital'); shot('53_digital',2); key(4,2); shot('54_digital2',1)
def w3(): add('Calendar','schedule'); shot('55_kalender',3)
def w4():
    p=find('Analog',False) or find('Calendar schedule',False)
    if p: hold(p[0],p[1]); shot('56_wmenue',1)
def schutz():
    sh('locksettings set-pin 1234'); sh(f'am start -n {P}/.Settings --es page hidden'); time.sleep(2.5); tap('Apps auswählen',w=3); tap('Chrome',w=1); shot('60_wahl',1); tap('Fertig',w=2); tap('Mit Displaysperre schützen',w=2); shot('61_an',1); key(3,1)
    sh(f'am start -n {P}/.Settings --es page hidden'); time.sleep(2.5); tap('Apps auswählen',w=3); shot('62_pin',1); sh('input text 1234'); key(66,3); shot('63_offen',1); key(4,1); key(3,1)
    sh(f'am start -n {P}/.Settings --es page hidden'); time.sleep(2.5); tap('Mit Displaysperre schützen',w=3); shot('64_pin2',1); key(4,2); key(4,2); shot('65_noch_an',1); key(3,1); sh('locksettings clear --old 1234')
def wechsel():
    a=spots(); sh('cmd uimode night yes'); time.sleep(4); b=spots(); shot('70_dunkel',1); sh('cmd uimode night no'); time.sleep(3)
    ov=[l.split()[-1] for l in sh('cmd overlay list android').splitlines() if 'cutout.emulation' in l]; L('overlay',ov[:3])
    if ov: sh('cmd overlay enable '+ov[0]); time.sleep(6); c=spots(); sh('cmd overlay disable '+ov[0]); time.sleep(5); d=spots()
    else: c=d='-'
    sh("settings put secure theme_customization_overlay_packages '{\"android.theme.customization.system_palette\":\"FF9000\",\"android.theme.customization.color_source\":\"preset\"}'"); time.sleep(8); e=spots(); L('Startbildschirm erstellt: vorher',a,'dunkel',b,'overlay an',c,'aus',d,'farben',e); shot('71_farben',1)
F=([upd] if A=='34' else [])+[start,sets,menus,liste,w1,w2,w3,w4,schutz,wechsel]
time.sleep(6); key(3,3); tap('Fertig')
for f in F: step(f)
open(O+'/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s 4711 -v 1500',240)[-600:]); key(3,3); shot('90_ende',2)
open(O+'/wlog.txt','w').write(sh('logcat -d | grep "log:" | tail -90'))
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -200'))
