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

def search():
    sw(540,1700,540,900,300); time.sleep(2); x=find('Suchen'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(3); sh('input text set'); time.sleep(3); sh('logcat -c'); key(66,5); shot('01_enter',0); L(sh('logcat -d | grep -E "START u0|klar" | tail -8'))
def search2():
    x=find('Suche'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(4); shot('02_suchleiste',0); sh('input text clo'); time.sleep(2); p=find('Clock'); sh('logcat -c'); 
    if p: sh(f'input tap {p[0]} {p[1]}')
    shot('03_antippen',4); L(sh('logcat -d | grep -E "START u0" | tail -4'))
def widget():
    hold(800,1800); time.sleep(2); tap('Widgets'); tap('Clock'); shot('04_uhren',2); n=[q for q in nodes() if '×' in q[0]]; L(n); sh(f'input tap {n[0][1]} {n[0][2]}'); time.sleep(4); tap('CREATE',w=4) or tap('Create',w=4); shot('05_widget',3); L(sh('dumpsys appwidget | grep -A3 "app.klar" | head -20'))
def widget2():
    key(3,2); L(Store:=sh(f'dumpsys appwidget | grep -c hostId')); shot('06_home',1)
def hidden():
    p=find('Maps'); hold(*p); time.sleep(1); tap('Ausblenden'); time.sleep(4); page('gest','07_g'); tap('Doppeltippen'); tap('Versteckte Apps'); shot('08_g',1); key(3,1); key(3,2)
    for d in ('0.06','0.1','0.15'):
        sh(f'input tap 800 1950; sleep {d}; input tap 800 1950'); shot('09_doppel_'+d,2)
        if find('Apps zum Verstecken auswählen'): L('DOPPELTIPP OK',d); break
    m=find('Maps'); 
    if m: hold(*m); shot('10_wieder',2)
def bars():
    page('glass','11_x',1); sw(540,1900,540,700,300); time.sleep(1); tap('Dunkel'); key(3,2); sw(540,1700,540,900,300); shot('12_dunkelliste',3)
def pages():
    p=find('YouTube'); sh(f'input motionevent DOWN {p[0]} {p[1]}; sleep 0.9; input motionevent MOVE 700 1300; input motionevent MOVE 1072 1500; sleep 1.1; input motionevent MOVE 540 1300; sleep 0.3; input motionevent MOVE 540 1301; input motionevent UP 540 1301'); shot('13_seite2',2); sw(300,1700,900,1700,150); shot('14_seite1',2); sw(900,1700,300,1700,150); shot('15_seite2',2)
for f in [search,search2,widget,widget2,hidden,bars,pages]: step(f)
sh('am force-stop '+P); key(3,6); shot('16_neustart',0)
open('out/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 80 -s 99 -v 1200',200)[-900:])
key(3,3); shot('17_nach_monkey',2)
open('out/crash.txt','w').write(sh('logcat -d -b crash')); open('out/logcat.txt','w').write(sh('logcat -d | grep -E "klar|AndroidRuntime|ANR in" | tail -200'))
