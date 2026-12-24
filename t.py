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
def tp(p,w=1.2):
    if p: sh(f'input tap {p[0]} {p[1]}'); time.sleep(w)
    return p
def titel(): x=[n[0] for n in nodes() if 'ausgewählt' in n[0] or n[0]=='Auswählen' or 'verschoben' in n[0] or 'ausgeblendet' in n[0] or 'entfernt' in n[0] or 'Ordner erstellt' in n[0]]; return x
def ort(t): return find(t)
def wo(*t): L('  Lage',[n for n in nodes() if n[0] in t or n[0].startswith('Ordner ')])
def zur(y=1952): sh(f'input tap 760 {y}'); time.sleep(2)
def startseite():
    wo('YouTube','Maps','Chrome'); hold(*find('YouTube')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Maps'); tap('Chrome'); tap('Verschieben',w=2); p=find('Neue Seite'); tp(p,1.5); shot('14_verschoben',0); zur(); key(3,2); shot('15_zurueck',.5); wo('YouTube','Maps','Chrome')
def buendel():
    hold(*find('YouTube')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Maps'); tap('Settings'); q=find('YouTube'); drag(q[0],q[1],540,1650); shot('17_abgelegt',.5); wo('YouTube','Maps','Settings')
    hold(*find('YouTube')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Maps'); tap('Verschieben',w=2); p=find('Dock'); tp(p,1.5); shot('18_dock_voll',0); wo('YouTube','Maps'); key(3,2)
    hold(*find('Chrome')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Photos'); p=find('Entfernen'); tp(p,1.5); shot('19_dock_leer',0); hold(*find('YouTube')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Maps'); tap('Verschieben',w=2); p=find('Dock'); tp(p,1.5); shot('19b_im_dock',0); wo('YouTube','Maps'); key(3,2)
def dazu():
    def leer(t,w): hold(960,1320); time.sleep(1.5); tap(t,w=w)
    leer('Apps hinzufügen',2.5); tap('Calendar'); tap('Camera'); tap('Clock'); shot('26_hinzu',.5); tap('Fertig',w=2.5); shot('27_dazu',.5)
    hold(960,1740); time.sleep(1.5); tap('Anordnung sperren'); q=find('Calendar')
    if q: hold(*q); time.sleep(1); shot('28a_gesperrt',.3); tap('Mehrere auswählen',w=2); shot('28_gesperrt',.5); key(4,1); key(3,2)
    hold(960,1740); time.sleep(1.5); tap('Anordnung entsperren')
def ordner():
    f=find('Ordner Google'); tp(f,2); hold(*find('Gmail')); time.sleep(1); tap('Mehrere auswählen',w=2); shot('20_im_ordner',.5); tap('Drive'); p=find('Entfernen'); tp(p,1.2); shot('21_entfernt',0); zur(); tp(find('Ordner Google'),2); shot('21b_wieder',.5); key(4,1.5)
def flaeche():
    hold(980,1500); time.sleep(1.5); shot('22_flaeche',.3); tap('Mehrere auswählen',w=2); sh('input tap 540 400'); time.sleep(1); shot('23_uhr_gewaehlt',.5); sh('input swipe 950 1500 150 1500 300'); time.sleep(2); sh('input tap 540 400'); time.sleep(1); shot('24_seite2',.5); L('über Seiten',titel()); key(4,1.5); shot('25_beendet',.5)
def liste():
    sw(540,1700,540,900,300); time.sleep(2); hold(*find('Clock')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Contacts'); tap('Camera'); p=find('Ausblenden'); tp(p,1.5); shot('32_ausgeblendet',0); zur(2204); shot('33_wieder_da',1)
    hold(*find('Clock')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Contacts'); tap('Kategorie',w=2); shot('34_kategorie',.5); tap('Spiele',w=3); tap('Spiele'); shot('34b_spiele',.5); tap('Alle')
    hold(*find('Clock')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Contacts'); tap('Hinzufügen',w=2); shot('35_hinzufuegen',.5); tap('Neue Seite',w=2.5); shot('36_neue_seite',0)
def ziehen_liste():
    sw(540,1700,540,900,300); time.sleep(2); hold(*find('Calendar')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Files'); q=find('Calendar'); drag(q[0],q[1],540,1650,'37_liste_ziehen'); shot('38_liste_abgelegt',1)
def versteckt():
    sw(540,1700,540,900,300); time.sleep(2); hold(*find('Clock')); time.sleep(1); tap('Mehrere auswählen',w=2); tap('Camera'); tap('Contacts'); tap('Ausblenden',w=3); key(4,2); key(3,2)
    sp.run(['adb','root'],capture_output=True); time.sleep(4); sp.run(['adb','wait-for-device'],timeout=60); D='/data/data/app.klar.launcher/shared_prefs'; f=sh(f'grep -l customx {D}/*.xml; ls {D}').split()[-1]; L('prefs',f)
    sh(f'am force-stop {P}; sed "s#</map>#<string name=\\"gDown\\">hidden</string></map>#" {D}/{f} > /data/local/tmp/p.xml; cat /data/local/tmp/p.xml > {D}/{f}'); key(3,8); dismiss(); sw(540,1300,540,1900,250); time.sleep(2); shot('40_ausgeblendete',.5)
    hold(*find('Clock')); time.sleep(1.5); shot('41_menue',.3); tap('Mehrere auswählen',w=2); tap('Camera'); shot('42_gewaehlt',.5); tap('Einblenden',w=3); shot('43_danach',.5); sw(540,1300,540,1900,250); time.sleep(2); shot('44_rest',.5); key(4,1); page('tour','50_tour'); scroll(); shot('51_tour2',1); key(3,2)
def affe(n,seed,anz):
    x=sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s {seed} -v {anz}',420); open(O+f'/monkey{n}.txt','w').write(x[-900:]); L('AFFE',n,'fertig' if 'Monkey finished' in x else 'ABGEBROCHEN'); key(3,3)
time.sleep(5); key(3,3); tap('Fertig'); dismiss()
if A=='34': r=sp.run(['adb','install','-r','KlarLauncher.apk'],capture_output=True,text=True); L('update',r.stdout); time.sleep(3); key(3,8); dismiss()
for f in [dazu,buendel,ordner,liste]: step(f)

sp.run(['adb','root'],capture_output=True); time.sleep(6)
def anr(n):
    fs=sh('ls /data/anr').split(); L('ANR-Dateien',n,fs)
    t=''
    for q in fs: t+='##### '+q+chr(10)+sh(f'grep -A45 -m1 "\\"main\\" prio" /data/anr/{q}')+chr(10)
    if fs: open(O+f'/anr{n}.txt','w').write(t); sh('rm -f /data/anr/*')
for n,(seed,m) in enumerate([(31,2000),(32,2000)]):
    affe(n+1,seed,m); anr(n+1); L(' Fokus',sh('dumpsys window | grep -E "mCurrentFocus|mFocusedApp" | head -3').strip())
for k in range(3):
    t=time.time(); sh(f'am start -W -n {P}/.Settings'); L(' Einstellungen offen nach',round(time.time()-t,2)); key(4,.7)
shot('90_ende',2); measure('Seiten wischen',sweep)
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -120'))
