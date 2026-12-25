from lib import *
import lib
K='app.klar.launcher'; C='app.klar.kalender'; U='app.klar.wecker'; G='app.klar.galerie'
init(C); sp.run(['adb','root']); time.sleep(5); sh('setprop persist.sys.timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna')
install('KlarLauncher.apk'); install('KlarWecker.apk','-g'); install('KlarKalender.apk','-g'); install('KlarGalerie.apk','-g'); sh('cmd role add-role-holder android.app.role.HOME '+K); time.sleep(3); key(3,8); tap('Fertig')
sh('settings put system time_12_24 24')
def na(t): L(t,'nächster Wecker:',sh('dumpsys alarm | grep -A3 -i "next alarm clock" | head -6').strip().replace('\n',' | ')[:300])
def wecker():
    init(U); start(w=5); shot('01_wecker'); texts()
    for t in ('Tagdienst','Nachtdienst'):
        p=find(t); tp(950,p[1]+10,1.5) if p else None
    shot('02_an'); na('beide an'); texts()
def urlaub():
    init(C); start(w=4); tap('26') or tp(806,770); p=[n for n in nodes() if n[0] in('Monatsansicht',)]; L(p)
    # 26.12. antippen: Samstag, vierte Woche
    tp(806,940,1.5); shot('03_26'); tap('Dienst ändern'); tap('Urlaub',w=3); shot('04_urlaub'); time.sleep(3); na('26. Urlaub'); init(U); start(w=3); shot('05_wecker_nach_urlaub'); texts()
def gruppe():
    init(C); start(w=3); tap('Einstellungen',w=2); tap('Meine Gruppe'); tap('Gruppe A',w=3); na('Gruppe A'); init(U); start(w=3); shot('06_gruppe_a'); texts(); init(C); start(w=2); tap('Meine Gruppe'); tap('Gruppe D',w=3); key(4,1)
def design():
    sh(f'am start -n {K}/.Settings --es page looks'); time.sleep(3); sw(540,1900,540,900,400); tap('Polarnacht',w=3)
    for n,q in (('10_wecker',U),('11_kalender',C),('12_galerie',G)): init(q); start(w=4); shot(n)
    sh(f'am start -n {K}/.Settings --es page looks'); time.sleep(3); sw(540,1900,540,900,400); tap('Abendrot',w=3) or tap('Perlen',w=3)
    for n,q in (('13_wecker',U),('14_kalender',C),('15_galerie',G)): init(q); start(w=4); shot(n)
def ohne():
    # Launcher entfernt: Apps behalten ihr Aussehen und laufen weiter
    key(3,1); sp.run(['adb','uninstall',K]); time.sleep(4)
    for n,q in (('20_wecker',U),('21_kalender',C),('22_galerie',G)): init(q); start(w=4); shot(n)
for f in (wecker,urlaub,gruppe,design,ohne): step(f)
end()
