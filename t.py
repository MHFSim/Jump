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
sp.run(['adb','install','KlarLauncher.apk']); sh('cmd role add-role-holder android.app.role.HOME '+P); sh('logcat -c')
key(3,8); shot('01_welcome',0); tap('Los geht’s')




def rec(n):
    sh('am start -n com.android.settings/.Settings',30); time.sleep(4)
    p=sp.Popen(['adb','shell','screenrecord --time-limit 7 --bit-rate 6000000 /sdcard/r.mp4']); time.sleep(2.2); key(3,2); sh('am start -n com.android.settings/.Settings'); p.wait(); time.sleep(1.5)
    sp.run(['adb','pull','/sdcard/r.mp4',f'{O}/{n}.mp4'],capture_output=True); key(3,2)
def looks():
    page('looks','02_designs'); sw(540,1900,540,500,300); shot('03_designs2',1.5)
    for n,(l,up) in enumerate([('Alpenluft',0),('Seide',0),('Koralle',0),('Perlen',1),('Polarnacht',1),('Abendrot',1),('Tiefsee',1),('Pur',1),('Klar',0)]):
        sh(f'am start -n {P}/.Settings --es page looks'); time.sleep(1.5)
        sw(540,700,540,2000,150); time.sleep(.6); sw(540,700,540,2000,150); time.sleep(.6)
        if up: sw(540,1900,540,900,400); time.sleep(1.2)
        if not find(l): sw(540,1900,540,900,400); time.sleep(1.2)
        tap(l); key(3,3); shot(f'1{n}_{l}',1)
def lens(): sw(540,1700,540,900,300); time.sleep(2); p=find('Clock'); sh(f'input tap {p[0]} {p[1]}'); time.sleep(3); key(3,2)
def freq():
    for a in ('Calendar','Clock','Settings','Photos'):
        sw(540,1700,540,900,300); time.sleep(2); p=find(a); 
        if p: sh(f'input tap {p[0]} {p[1]}'); time.sleep(2.5)
        key(3,1.5)
    sw(540,1700,540,900,300); shot('30_oft',2.5)
def glass(): page('glass','31_glas'); sw(540,1900,540,900,400); shot('32_glas2',1.5)
def folder(): p=find('Ordner Google'); sh(f'input tap {p[0]} {p[1]}'); shot('33_ordner',2.5)
if A=='36':
    for f in [looks,freq,glass,folder]: step(f)
    rec('r_36')
    open(O+'/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 80 -s 21 -v 1200',200)[-600:]); key(3,3); shot('40_ende',2)
else:
    rec('r1_ohne'); L(sh('cmd wallpaper help')[:400]); L(sh('cmd wallpaper set-dim-amount 1.0')); rec('r2_ohne_schwarz'); shot('r2',0); sh('cmd wallpaper set-dim-amount 0.0')
    sh('am force-stop '+P); key(3,7); shot('20_frage',0); tap('Angleichen'); time.sleep(5); L(sh('dumpsys wallpaper | head -40')); rec('r3_nahtlos'); shot('21_danach',1)
    sh('settings put system x 1'); sh('input keyevent 26'); time.sleep(1); sh('input keyevent 26'); shot('22_sperre',2); sh('wm dismiss-keyguard'); time.sleep(1)
    sp.run(['adb','uninstall',P]); sp.run(['adb','install','B.apk']); sh('cmd role add-role-holder android.app.role.HOME '+P); key(3,7); tap('Los geht’s'); rec('r4_B'); sh('cmd wallpaper set-dim-amount 1.0'); rec('r5_B_schwarz')
open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -200'))
