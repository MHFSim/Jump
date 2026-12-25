from lib import *
import lib,json
init('app.klar.kalender'); K='app.klar.launcher'; W='app.klar.wecker'
sp.run(['adb','root']); time.sleep(5); sh('setprop persist.sys.timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna'); sh('settings put system time_12_24 24')
sh('wm density 480'); sh('settings put system font_scale 1.1'); sh('cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3)
install('KlarLauncher.apk'); install('alt.apk','-g'); sh('cmd role add-role-holder android.app.role.HOME '+K); time.sleep(3); key(3,6); tap('Fertig'); L('Zeit',sh('date').strip())
def bereit():
    for _ in range(12):
        start(w=3)
        if 'app.klar.kalender' in sh('dumpsys activity activities | grep -m1 topResumedActivity'): return
        key(4,1); key(3,3); time.sleep(8)
    L('App kommt nicht nach vorn',sh('dumpsys activity activities | grep -m1 topResumedActivity'))
def datei():
    x=sh('cat /data/data/app.klar.kalender/files/termine.json').strip()
    try:
        for e in json.loads(x): L('   ',e['i'],e['t'],'Tag',e['f'],'-',e['z'],'%02d:%02d-%02d:%02d'%(e['fm']//60,e['fm']%60,e['zm']//60,e['zm']%60),'ganz' if e['a'] else '',e['r'],'aus',e['s'],'erinnern',e['e'])
    except Exception as z: L('   Datei',x[:200])
EV="content://com.android.calendar/events"
def umzug():
    bereit()
    for _ in range(8):
        if tap('Neuer Termin',w=4): break
        time.sleep(5); start(w=4)
    key(4,1); key(4,1); start(w=2); x=sh("content query --uri content://com.android.calendar/calendars --projection _id:name:account_name"); L(x.strip()); c=(re.search(r'_id=(\d+), name=Klar',x) or re.search(r'(1)','1')).group(1)
    S=EV+"?caller_is_syncadapter=true&account_name=Klar&account_type=LOCAL"; d=int(sh('date +%s').strip())//86400*86400
    def ins(t,b,extra,u=EV): sh(f"content insert --uri '{u}' --bind calendar_id:i:{c} --bind title:s:'{t}' --bind dtstart:l:{b}000 --bind eventTimezone:s:Europe/Vienna {extra}")
    ins('Alter Termin',d+86400+9*3600,f'--bind dtend:l:{d+86400+10*3600}000'); ins('Alter Urlaub',d+5*86400,f'--bind dtend:l:{d+8*86400}000 --bind allDay:i:1'); ins('Alte Serie',d+2*86400+6*3600,'--bind duration:s:P1800S --bind rrule:s:FREQ=WEEKLY --bind _sync_id:s:k1',S)
    ins('Alte Serie',d+9*86400+6*3600,f'--bind dtend:l:{d+9*86400+6*3600+1800}000 --bind original_id:i:3 --bind original_sync_id:s:k1 --bind originalInstanceTime:l:{d+9*86400+6*3600}000 --bind eventStatus:i:2',S)
    L(sh(f"content query --uri {EV} --projection _id:title:dtstart:rrule:original_id:eventStatus").strip())
    key(4,1); install('KlarKalender.apk'); sh('logcat -c'); start(w=4); shot('01_nach_update',.2); texts(); datei(); L('alter Kalender weg:',sh("content query --uri content://com.android.calendar/calendars --projection _id:name").strip()); key(3,1); sh('am kill app.klar.kalender'); sh('am force-stop app.klar.kalender'); time.sleep(2); L('Zugriff nach Umzug:',sh('dumpsys package app.klar.kalender | grep -E "CALENDAR: granted"').strip()); start(w=4); shot('02_neustart',.3); texts()
def eintragen():
    tap('Eintragen',w=1.5); shot('03_auswahl',.3); tap('Termin',w=2.5); text('Mit Tastatur'); shot('04_formular',.5); L('Titel',[n[0] for n in nodes() if 'Tastatur' in n[0]]); tap('Fertig',w=2.5); shot('05_fertig',.1); key(4,1); start(w=2)
    if sh('dumpsys activity activities | grep -m1 topResumed').find('permission')>0: shot('05b_hinweise'); tap('Allow')
    datei(); tap('Mit Tastatur',exact=False,w=2); sw(540,1800,540,700,300); shot('06_bearbeiten_unten',.3); tap('Türkis'); tap('Speichern',w=2.5); shot('07_rot',.2)
def serie():
    tap('Termine',w=2); shot('08_termine',.3); tap('Alte Serie',exact=False,w=2); p=find('Beginn Uhrzeit'); tp(*p,1.5); sw(400,1450,400,1250,200); tap('Fertig',w=1.5); tap('Fertig',w=1.5); shot('09_serie',.3); tap('Alle Termine der Serie',w=2.5); datei(); tap('Termine',w=2); tap('Alte Serie',exact=False,w=2); tap('Löschen',w=1.5); tap('Nur diesen Termin',w=2.5); datei(); shot('10_danach',.2); texts()
def neu():
    tap('Neu',w=2); shot('11_neu',.5); texts(); f=find('Zahnarzt',False)
    for q in ('Zahnarzt morgen 14:30','Kino Freitag um 20 Uhr','Skitag 2.1. bis 4.1.','Friseur 28.12. von 9 bis 10 Uhr','Training jeden Tag 18:15','Einkaufen'):
        tp(f[0]-100,f[1],1); text(q,1.5); L('  versteht:',q,'->',[n[0] for n in nodes() if '\u00b7' in n[0]][:1]);
        if 'Zahn' in q: shot('12_schnell',.2)
        tap('Schnell eintragen',w=2.5)
        if 'Zahn' in q: shot('13_gemeldet',.1); tap('Allow')
    datei(); shot('14_neuzugaenge',.5); tap('Aufgabe',w=1.5); text('Reifen wechseln'); shot('15_aufgabe',.3); tap('Speichern',w=2); sw(540,1700,540,900,300); shot('16_aufgaben',.5); tap('Offen',w=1.2); shot('17_abgehakt',.2)
    start(w=1); tap('Monat'); tap('Neu',w=2); tap('Geburtstag',w=2.5); text('Anna'); shot('18_geburtstag',.3); tap('Fertig',w=3); tap('Neu',w=1.5); tap('Urlaub',w=1.5); tap('Heute',w=1.5); tap('Heute',w=2.5); shot('19_urlaub',.2); tap('Rückgängig',w=1.5); shot('19b_zurueck',.2)
def monat():
    tap('Monat'); p=find('Monatsansicht'); L(p); hold(int(1080*5.5/7),p[1]+60,1.5); shot('20_halten',.3); tap('Dienst ändern',w=1.5); shot('21_dienst',.3); tap('Nachtdienst',w=2); shot('22_danach',.3)
def widgets():
    tap('Widgets',w=2); shot('30_widgets',.5); texts(); tap('Calendar',w=2); shot('31_auswahl',.5); tap('Calendar schedule',w=2.5); tap('Create',w=3); shot('32_eins',1); tap('Widget hinzufügen',w=2); tap('Calendar month view',w=2.5); tap('Create',w=3); shot('34_zwei',1.5); texts(); tap('Widget entfernen',w=1.5); tap('Entfernen',w=2); shot('36_entfernt',.5)
def einst():
    tap('Monat'); tap('Einstellungen',w=2); shot('40_einst',.3); texts(); tap('Rhythmus',w=2); shot('41_rhythmus',.3); key(4,1.5); sw(540,1700,540,300,300); tap('Sicherung speichern',w=4); shot('42_speichern',.3); (tap('SAVE',w=3) or tap('Save',w=3)); shot('43_gespeichert',.1); sh('cp /data/data/app.klar.kalender/files/termine.json /sdcard/vorher.json')
    tap('Sicherung wiederherstellen',w=4); shot('44_oeffnen',.3); tap('Klar-Kalender-Sicherung.json',w=3); shot('45_frage',.3); tap('Wiederherstellen',w=3); shot('46_wieder',.1); L('gleich nach Wiederherstellen:',sh('md5sum /sdcard/vorher.json /data/data/app.klar.kalender/files/termine.json').split()[::2])
def erinnern():
    d=int(sh('date +%s').strip())+170; d-=d%60; sh('pm grant app.klar.kalender android.permission.POST_NOTIFICATIONS'); sh(f"am start -a android.intent.action.INSERT -t vnd.android.cursor.dir/event -n {lib.P}/.Main --es title Tabletten --el beginTime {d}000 --el endTime {d+900}000"); time.sleep(3); sw(540,1700,540,900,300); tap('Erinnerung',w=1.5); tap('Zum Beginn',w=1.5); tap('Fertig',w=2); L(sh('dumpsys alarm | grep -B2 -A6 erinnern | head -14').strip()); key(3,1); sh('am kill app.klar.kalender'); L('Prozess beendet:',sh('pidof app.klar.kalender').strip()=='')
    for _ in range(20):
        time.sleep(10)
        if 'app.klar.kalender' in sh('dumpsys notification | grep "pkg=app.klar.kalender"'): L('ERINNERUNG da',sh('date').strip()); break
    else: L('KEINE ERINNERUNG')
def wecker():
    install('KlarWecker.apk','-g'); init(W); start(w=6); shot('50_wecker',.5); texts(); tap('Einstellungen',w=2); shot('51_einst',.3); key(3,1); key(3,2); hold(960,1450); shot('52a',.3); tap('Widgets',w=3)
    for i in range(12):
        p=find('Klar Wecker')
        if p: break
        sw(540,1700,540,1000,400)
    tp(*p,2.5); shot('52_auswahl',.5); p=find('Dienst-Wecker',False); tp(*p,3); tap('Create',w=3); shot('53_widget',2); texts()
    p=find('Tagdienst wecken',False); L('Schalter',p)
    if p: tp(*p,3); shot('54_geschaltet',.5); L(sh('dumpsys alarm | grep -A3 -i "next alarm clock" | head -4').strip()); texts()
    init('app.klar.kalender')
def dunkel():
    sh(f'am start -n {K}/.Settings --es page looks'); time.sleep(3); sw(540,1700,540,700,400); tap('Polarnacht',w=3); start(w=4); shot('60_monat',.5); tap('Neu',w=2); shot('61_neu',.5); key(3,3); shot('62_startseite',2)
for f in [umzug,eintragen,serie,neu,monat,widgets,einst,erinnern,dunkel,wecker]:
    step(f); init('app.klar.kalender'); key(4,.5); key(4,.5); key(4,.5); start(w=2.5)
    if f is not wecker and not sh('pidof app.klar.kalender').strip(): L('PROZESS WEG nach',f.__name__)
for n,x in ((1,7),(2,99),(3,12)): tap('Neu') if n==2 else tap('Monat'); monkey(n,x,1500); sh('am force-stop '+lib.P); start(w=3)
shot('90_ende'); end()
