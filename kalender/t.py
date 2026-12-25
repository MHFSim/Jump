from lib import *
import lib
init('app.klar.kalender'); K='app.klar.launcher'
sp.run(['adb','root']); time.sleep(5); sh('setprop persist.sys.timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna'); sh('settings put system time_12_24 24')
install('KlarLauncher.apk'); install('alt.apk'); sh('cmd role add-role-holder android.app.role.HOME '+K); time.sleep(3); key(3,6); tap('Fertig'); L('Zeit',sh('date').strip())
EV="content query --uri content://com.android.calendar/events --projection _id:title:dtstart:dtend:allDay:calendar_id:rrule"
def update():
    start(w=4); key(4,1); key(4,1); start(w=2); install('KlarKalender.apk'); sh('logcat -c'); start(w=4); shot('01_nach_update'); texts()
def ohne_zugriff():
    tap('Eintragen',w=1.5); shot('02_eintragen'); texts(); tap('Termin',w=2); shot('02b_frage'); tap('Allow',w=1.5); shot('02c_frage'); tap('Allow',w=3); shot('03_formular',1); L('Formular nach Erlaubnis',find('Fertig')); text('Mit Tastatur'); shot('04_tastatur',.5); L('Titel im Feld',[n[0] for n in nodes() if 'Tastatur' in n[0]]); tap('Fertig',w=3); shot('05_eingetragen',.2); L(sh(EV).strip())
cals={}
def kal(name,col):
    u="'content://com.android.calendar/calendars?caller_is_syncadapter=true&account_name=Test&account_type=LOCAL'"
    sh(f"content insert --uri {u} --bind account_name:s:Test --bind account_type:s:LOCAL --bind name:s:{name} --bind calendar_displayName:s:{name} --bind calendar_color:i:{col} --bind calendar_access_level:i:700 --bind ownerAccount:s:Test --bind visible:i:1 --bind sync_events:i:1")
    x=sh("content query --uri content://com.android.calendar/calendars --projection _id:name"); L(x.strip()); cals[name]=int(re.search(r'_id=(\d+), name='+name,x).group(1))
def ev(cal,t,tag,h,dauer,extra='',ganz=0):
    d=int(sh('date +%s').strip()); b=(d//86400+tag)*86400+(0 if ganz else (h*3600-3600)); e=b+(86400*dauer if ganz else dauer*60)
    sh(f"content insert --uri content://com.android.calendar/events --bind calendar_id:i:{cals[cal]} --bind title:s:'{t}' --bind dtstart:l:{b}000 --bind eventTimezone:s:{'UTC' if ganz else 'Europe/Vienna'} --bind allDay:i:{ganz} "+(extra or f"--bind dtend:l:{e}000"))
def daten():
    kal('Familie',-1751443); kal('Arbeit',-15554948)
    ev('Familie','Weihnachtsessen bei Oma',0,18,150); ev('Familie','Zahnarzt',4,9,45); ev('Arbeit','Teambesprechung',3,14,60); ev('Familie','Urlaub in Kärnten',10,0,5,ganz=1); ev('Familie','Geburtstag Mama',6,0,1,ganz=1); ev('Arbeit','Schulung Erste Hilfe',3,10,180); ev('Familie','Müllabfuhr',2,7,0,extra="--bind duration:s:P1800S --bind rrule:s:FREQ=WEEKLY")
    start(w=4); shot('03_mit_terminen',1)
def samsung():
    # schmale Tastaturleiste, Leistenwechsel beim Tippen
    sh('settings put secure show_ime_with_hard_keyboard 0'); start(w=2); tap('Eintragen'); tap('Termin',w=2.5); text('Leis'); sh('cmd overlay enable-exclusive com.android.internal.systemui.navbar.threebutton'); time.sleep(3); text('tenwechsel'); L('Titel',[n[0] for n in nodes()][:14]); shot('06_leiste',.3); sh('cmd overlay enable-exclusive com.android.internal.systemui.navbar.gestural'); time.sleep(3); L('Titel danach',[n[0] for n in nodes()][:14]); tap('Fertig',w=3); L(sh(EV+" --where \"title like 'Leis%'\"").strip())
def fremd():
    # schreibbarer Kalender eines fremden Kontos (wie Samsung-Geburtstage) darf nicht das Ziel sein
    u="'content://com.android.calendar/calendars?caller_is_syncadapter=true&account_name=A&account_type=local.samsungbirthday'"
    sh(f"content insert --uri {u} --bind account_name:s:A --bind account_type:s:local.samsungbirthday --bind name:s:Geb --bind calendar_displayName:s:Geb --bind calendar_color:i:-1 --bind calendar_access_level:i:700 --bind ownerAccount:s:A --bind visible:i:1 --bind sync_events:i:1"); L(sh('content query --uri content://com.android.calendar/calendars --projection _id:name:account_type').strip())
    tap('Neu',w=2); shot('10_neu',.5); texts()
    for q in ('Zahnarzt morgen 14:30','Kino Freitag um 20 Uhr','Skitag 2.1. bis 4.1.','Friseur 28.12. von 9 bis 10 Uhr','Training jeden Tag 18:15','Einkaufen'):
        p=[n for n in nodes() if 'Zahnarzt morgen' in n[0] and n[2]<700]
        tp(540,345,1); text(q,1.2); L('  versteht:',q,'->',[n[0] for n in nodes() if '\u00b7' in n[0]][:1])
        if 'Zahn' in q: shot('11_schnell',.2)
        tap('Schnell eintragen',w=2)
        if 'Zahn' in q: shot('12_gemeldet',.1)
    shot('13_neuzugaenge',1); L(sh(EV).strip()); start(w=2)
def rest():
    tap('Neu',w=1.5); tap('Aufgabe',w=1.5); text('Reifen wechseln'); shot('14_aufgabe',.3); tap('Speichern',w=2); tap('Aufgabe',w=1.5); text('Paket abholen'); tap('Ohne Datum'); tap('Speichern',w=2); shot('15_aufgaben',.3); tap('Offen',w=1.2); shot('16_abgehakt',.2)
    sw(540,900,540,1700,200); tap('Geburtstag',w=2.5); text('Anna'); shot('17_geburtstag',.3); tap('Fertig',w=3); tap('Neu',w=1.5); tap('Urlaub',w=1.5); shot('18_urlaub',.3); tap('Heute',w=1.5); tap('Heute',w=2.5); shot('19_monat',.2); tap('Rückgängig',w=1.5); shot('19b_zurueck',.2); L(sh(EV+" --where \"title like 'Geb%'\"").strip())
def halten():
    tap('Monat'); hold(806,900,1.5); shot('20_halten',.3); texts(); tap('Dienst ändern',w=1.5); shot('21_dienst',.3); tap('Nachtdienst',w=2); shot('22_danach',.3); hold(806,900,1.5); tap('Dienst ändern',w=1.5); tap('Wie im Dienstplan',w=2)
def widgets():
    tap('Widgets',w=2); shot('30_widgets',.5); texts(); tap('Calendar',w=2); shot('31_auswahl',.5); texts(); tap('Calendar schedule',w=2.5); tap('Create',w=3); shot('32_eins',1); tap('Widget hinzufügen',w=2); shot('33_liste',.5); tap('Calendar month view',w=2.5); tap('Create',w=3); shot('34_zwei',1.5); texts(); tap('Calendar schedule',w=2); shot('35_gewechselt',.5); tap('Widget entfernen',w=1.5); tap('Entfernen',w=2); shot('36_entfernt',.5)
def einst():
    tap('Monat'); tap('Einstellungen',w=2); shot('40_einst',.3); tap('Rhythmus',w=2); shot('41_rhythmus',.3); key(4,1.5); sw(540,1900,540,300,300); sw(540,1900,540,300,300); shot('42_unten',.8); tap('Diagnosedaten kopieren'); key(4,1); tap('Termine',w=2); shot('43_termine',.5)
def wecker():
    install('KlarWecker.apk'); init('app.klar.wecker'); start(w=5); tap('Allow',w=1.5); shot('50_wecker',.5); texts(); init('app.klar.kalender')
def dunkel():
    sh(f'am start -n {K}/.Settings --es page looks'); time.sleep(3); sw(540,1900,540,900,400); tap('Polarnacht',w=3); start(w=4); shot('60_monat',.5); tap('Neu',w=2); shot('61_neu',.5)
for f in [update,ohne_zugriff,daten,samsung,fremd,rest,halten,widgets,einst,wecker,dunkel]:
    step(f); key(4,.5); key(4,.5); key(4,.5); start(w=2.5)
    if not sh('pidof app.klar.kalender').strip(): L('PROZESS WEG nach',f.__name__)
for n,x in ((1,7),(2,99),(3,12)): tap('Neu') if n==2 else tap('Monat'); monkey(n,x,1500); sh('am force-stop '+lib.P); start(w=3)
shot('90_ende'); end()
