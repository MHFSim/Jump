"""Hilfen für die Emulator-Tests. Aufruf im App-Ordner: python3 t.py <api>"""
import subprocess as sp,re,time,sys,os
A=sys.argv[1]; O='out/'+A; os.makedirs(O,exist_ok=True); P=''
def init(pkg):
    global P; P=pkg
def sh(c,t=60):
    try: return sp.run(['adb','shell',c],capture_output=True,text=True,timeout=t).stdout
    except Exception as e: return ''
log=open(O+'/log.txt','w')
def L(*a): print(*a,file=log,flush=True)
def install(f,*o): L('install',f,sp.run(['adb','install','-r',*o,f],capture_output=True,text=True).stdout.strip()[-120:])
def shot(n,w=1.5):
    time.sleep(w); open(f'{O}/{n}.png','wb').write(sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
    L(n,'pid',sh('pidof '+P).strip(),re.sub(r'.*u0 ','',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()))
def nodes():
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml'); x=sh('cat /sdcard/u.xml'); r=[]
    for m in re.finditer(r'<node [^>]*>',x):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0))); b=list(map(int,re.findall(r'\d+',a.get('bounds','0 0 0 0'))))[:4]
        for k in {a.get('text',''),a.get('content-desc','')}-{''}: r.append((k,(b[0]+b[2])//2,(b[1]+b[3])//2))
    return r
def texts(): L('  Texte',[n[0] for n in nodes()][:60])
def find(t,exact=True):
    for n,x,y in nodes():
        if (n==t if exact else t in n) and x+y>0: return x,y
    L('NICHT GEFUNDEN',t); return None
def tap(t,exact=True,w=1.5):
    p=find(t,exact)
    if p: sh(f'input tap {p[0]} {p[1]}'); time.sleep(w)
    return p
def tp(x,y,w=1): sh(f'input tap {x} {y}'); time.sleep(w)
def hold(x,y,w=1): sh(f'input swipe {x} {y} {x} {y} 900'); time.sleep(w)
def sw(*a,w=1): sh('input swipe '+' '.join(map(str,a))); time.sleep(w)
def key(n,w=1): sh(f'input keyevent {n}'); time.sleep(w)
def text(s,w=1): sh("input text '"+s.replace(' ','%s')+"'"); time.sleep(w)
def start(extra='',act='.Main',w=3): sh(f'am start -n {P}/{act} {extra}'); time.sleep(w)
def grant(*p):
    for x in p: sh(f'pm grant {P} android.permission.{x}')
def step(f):
    try: L('---',f.__name__); f()
    except Exception as e: L('FEHLER',f.__name__,repr(e))
def monkey(n,seed,anz):
    x=sh(f'monkey -p {P} --pct-syskeys 0 --throttle 70 -s {seed} -v {anz}',420); open(O+f'/monkey{n}.txt','w').write(x[-900:]); L('ZUFALLSTEST',n,'fertig' if 'Monkey finished' in x else 'ABGEBROCHEN')
def end():
    open(O+'/crash.txt','w').write(sh('logcat -d -b crash')); open(O+'/logcat.txt','w').write(sh('logcat -d | grep -E " klar |AndroidRuntime|ANR in" | tail -150'))
