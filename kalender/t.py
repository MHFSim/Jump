from lib import *
import lib
init('app.klar.kalender'); K='app.klar.launcher'; W='app.klar.wecker'
sp.run(['adb','root']); time.sleep(5); sh('setprop persist.sys.timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna'); sh('settings put system time_12_24 24')
sh('wm density 480'); sh('settings put system font_scale 1.1'); sh('cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3)
install('alt_wecker.apk','-g'); install('KlarLauncher.apk'); install('KlarKalender.apk'); sh('cmd role add-role-holder android.app.role.HOME '+K); time.sleep(3); key(3,8); tap('Fertig')
def nw(t): L(t,sh('dumpsys alarm | grep -A3 -i "next alarm clock" | head -3').strip().replace('\n',' ')[:200])
def wecker():
    init(W)
    for _ in range(8):
        start(w=4); p=find('Tagdienst wecken')
        if p: break
        time.sleep(5)
    tp(*p,2); nw('1.0:'); install('KlarWecker.apk'); time.sleep(3); nw('nach Update:'); start(w=4); shot('01_wecker',.3); init('app.klar.kalender')
def kal():
    for _ in range(8):
        start(w=4)
        if find('Eintragen'): break
        time.sleep(5)
    shot('02_leer',.3); tap('Einstellungen',w=2); tap('Rhythmus',w=2); shot('03_rhythmus',.5); key(4,1); key(4,1); tap('Eintragen',w=1.5); tap('Urlaub',w=1.5); sw(100,100,100,101,50); tap('Heute',w=1.5); tap('Heute',w=2.5); shot('04_urlaub',.1); nw('heute Urlaub:'); tap('Neu',w=2); f=find('Zahnarzt',False); tp(f[0]-100,f[1],1); text('Pizza heute 23:30',1); tap('Schnell eintragen',w=2.5); shot('05_pizza',.1); texts()
def launcher():
    key(3,2); key(3,2); hold(960,1450); shot('06_menue',.5); key(4,1); sh(f'am start -n {K}/.Settings'); shot('07_einst',3)
for f in (wecker,kal,launcher): step(f); init('app.klar.kalender')
for q,s in ((W,5),('app.klar.kalender',21),('app.klar.kalender',77),(K,9)):
    init(q); start(w=3) if q!=K else key(3,2); monkey(s,s,1500)
shot('90'); end()
