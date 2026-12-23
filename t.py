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
def drawer(): sw(540,1700,540,900,300); shot('02_drawer',3); sw(850,1300,250,1310,250); shot('03_kategorie',2); tap('Alle'); x=find('Suchen'); sh(f'input tap {x[0]} {x[1]}'); time.sleep(2); sh('input text ma'); shot('04_suche',2); key(66,4); shot('05_gestartet',0)
def slow(): sw(540,1700,540,1200,900); shot('06_langsam',2); sw(540,900,540,1700,300); shot('07_zu',2)
def menu(): hold(800,1800); shot('08_menue',2); tap('Widgets'); shot('09_widgets',2); tap('Calendar'); shot('10_widgetwahl',2); n=[q for q in nodes() if '×' in q[0]]; L(n); sh(f'input tap {n[0][1]} {n[0][2]}'); shot('11_widget',5)
def resize():
    n=[q for q in nodes()]; hold(540,466); shot('12_uhrmenue',1); tap('Größe ändern'); shot('13_groesse',1); sh('input motionevent DOWN 540 757; input motionevent MOVE 540 640; input motionevent MOVE 540 500; input motionevent MOVE 540 440; input motionevent UP 540 440'); shot('14_kleiner',1); sh('input tap 540 1900'); time.sleep(1)
def hide(): p=find('Maps'); hold(*p); time.sleep(1); tap('Ausblenden'); shot('15_versteckt',2); page('hidden','16_set_hidden'); tap('Mit Displaysperre schützen',0); tap('Mit Displaysperre schützen',0); 
def gesture():
    page('gest','17_set_gest'); tap('Doppeltippen'); shot('18_aktion',1); tap('Versteckte Apps'); key(3,1); key(3,1); sh('input tap 800 1800; input tap 800 1800'); shot('19_doppeltipp',2)
def folderout(): p=find('Ordner Google'); sh(f'input tap {p[0]} {p[1]}'); shot('20_ordner',2); q=find('Gmail'); drag(q[0],q[1],800,1750,'21_raus'); shot('22_abgelegt',1)
def fromdrawer(): sw(540,1700,540,900,300); time.sleep(2); q=find('Calculator') or find('Calendar'); drag(q[0],q[1],600,1750,'23_ausliste'); shot('24_da',1)
def dockd(): p=find('Phone'); q=find('Chrome'); drag(p[0],p[1],q[0]+75,q[1],'25_dock'); shot('26_dockneu',1)
def edit(): p=find('YouTube'); hold(*p); time.sleep(1); tap('Name, Icon, Kategorie'); shot('27_app',1); tap('Kategorie'); shot('28_kat',1)
def sets():
    for p in ['','icons','home','dock','drawer','folder','access','backup']: page(p,'3_'+(p or 'main'))
def look():
    page('glass','40_glas'); sw(540,1900,540,700,300); time.sleep(1); tap('Dunkel'); shot('41_dunkel',1.5); page('icons','42_icons'); tap('Glas'); tap('Kreis'); shot('43_glasicons',2); key(3,2); shot('44_home_dunkel',2); sw(540,1700,540,900,300); shot('45_liste_dunkel',3)
def night(): page('glass','46_x'); sw(900,850,150,850,300); time.sleep(1); tap('Nordlicht') or tap('Dämmerung'); page('icons','47_x',1); tap('Einfarbig'); key(3,2); shot('48_nacht',2)
def bigfont(): sh('settings put system font_scale 1.3'); time.sleep(4); key(3,2); shot('49_gross',2); page('','50_gross_set'); sh('settings put system font_scale 1.0'); time.sleep(3)
for f in [drawer,slow,menu,resize,hide,gesture,folderout,fromdrawer,dockd,edit,sets,look,night,bigfont]: step(f)
sh('am force-stop '+P); key(3,6); shot('60_neustart',0)
open('out/monkey.txt','w').write(sh(f'monkey -p {P} --pct-syskeys 0 --throttle 80 -s 11 --ignore-security-exceptions -v 1500',200)[-1500:])
key(3,3); shot('61_nach_monkey',2)
open('out/crash.txt','w').write(sh('logcat -d -b crash')); open('out/logcat.txt','w').write(sh('logcat -d | grep -E "klar|AndroidRuntime|ANR in" | tail -200'))
