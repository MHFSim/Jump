import subprocess as sp,re,time,sys,os
P='app.klar.launcher'; os.makedirs('out',exist_ok=True)
def sh(c,t=60):
    try: return sp.run(['adb','shell',c],capture_output=True,text=True,timeout=t).stdout
    except Exception as e: return ''
log=open('out/log.txt','w')
def L(*a): print(*a,file=log,flush=True)
def shot(n,w=1.5):
    time.sleep(w); open(f'out/{n}.png','wb').write(sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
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



def g(): page('gest','02_gesten'); page('icons','03_icons'); page('','04_main')
def d(): sh('input tap 800 1950; sleep 0.06; input tap 800 1950'); shot('05_doppel',3)
def q(): sw(540,1300,540,2000,300); shot('06_benachr',2)
def l(): sw(540,1700,540,900,300); shot('07_liste',2)
for f in [g,d,q,l]: step(f)
open('out/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 80 -s 5 -v 800',200)[-600:])
key(3,3); shot('08_ende',2)
open('out/crash.txt','w').write(sh('logcat -d -b crash')); open('out/logcat.txt','w').write(sh('logcat -d | grep -E "klar|AndroidRuntime|ANR in" | tail -200'))
