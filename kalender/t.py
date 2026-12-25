from lib import *
import lib
init('app.klar.kalender'); K='app.klar.launcher'
sp.run(['adb','root']); time.sleep(5); sh('setprop persist.sys.timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna'); sh('settings put system time_12_24 24')
install('KlarLauncher.apk'); install('KlarKalender.apk'); sh('cmd role add-role-holder android.app.role.HOME '+K); time.sleep(3); key(3,6); shot('00_klar',1); tap('Fertig')
L('Zeit',sh('date').strip()); sh('logcat -c')
def erst():
    start(w=4); shot('01_frage'); texts(); tap('Allow',w=1.5) or tap('Zulassen'); shot('01b_frage2',.5); tap('Allow',w=2); shot('02_monat',2); texts()
    if not sh('pidof '+lib.P).strip(): end(); sys.exit()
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
def blaettern():
    def m(t): L(t,[n[0] for n in nodes()][:3])
    sw(900,900,150,900,200,w=1.5); shot('04_wisch',.3); m('200ms'); sw(900,900,150,900,500,w=1.5); m('500ms'); shot('04b',.1); sw(150,900,900,900,500,w=1.5); m('zurueck'); tap('Heute'); m('heute')
    sh('input motionevent DOWN 900 900; input motionevent MOVE 700 900; input motionevent MOVE 500 900; input motionevent MOVE 450 900'); shot('04c_mitte',.2); sh('input motionevent UP 450 900'); time.sleep(1.5); m('gezogen'); tap('Heute')
def dienst():
    tap('Dienst ändern'); shot('06_dienst_aendern',.6); tap('Urlaub',w=2); shot('07_urlaub',.3); tap('Dienst ändern'); tap('Wie im Dienstplan',w=1.5); tap('Dienst',w=2); shot('08_dienst',.3); sw(540,1900,540,700,300); shot('08b_dienst',.6)
def termine():
    tap('Termine',w=2); shot('09_termine',.5); tap('Müllabfuhr',exact=False,w=2.5); shot('10_serie',.3); texts(); key(4,1.5); tap('Neuer Termin',w=2.5); text('Friseur'); shot('11_neu',.5); key(4,1); tap('Beginn Uhrzeit',w=1.5); shot('12_zeit',.5); sw(420,1500,420,1300,200); shot('12b_zeit',.8); tap('Fertig'); tap('Beginn'); shot('13_datum',.5); key(4,1); tap('Erinnerung'); shot('14_erinnerung',.5); tap('Zum Beginn'); sw(540,1900,540,700,300); shot('15_form',.5); tap('Speichern',w=3); shot('16_gespeichert',.3); L(sh("content query --uri content://com.android.calendar/events --projection _id:title:dtstart:dtend:calendar_id:rrule").strip()); texts()
def serie():
    tap('Termine',w=2); tap('Müllabfuhr',exact=False,w=2.5); tap('Löschen'); shot('17_serie_loeschen',.5); tap('Nur diesen Termin',w=2); shot('18_weg',.3); L('Serie nach Löschen',[n[0] for n in nodes() if 'Müll' in n[0] or n[0] in ('27','3','10')]); L(sh("content query --uri content://com.android.calendar/events --projection _id:title:original_id:original_sync_id:eventStatus:_sync_id").strip()); tap('Müllabfuhr',exact=False,w=2.5); p=find('Beginn Uhrzeit'); tp(*p,1.5); sw(420,1500,420,1300,200); tap('Fertig'); sw(540,1900,540,700,300); tap('Speichern'); shot('18b_welche',.3); tap('Nur diesen Termin',w=3); start(w=2); tap('Termine',w=2); shot('18c_verschoben',.3); texts()
def einstellungen():
    tap('Monat',w=1.5); tap('Einstellungen',w=2); shot('19_einst',.3); sw(540,1900,540,500,300); shot('20_einst',.8); sw(540,1900,540,500,300); shot('21_einst',.8); sw(540,600,540,2200,200); sw(540,600,540,2200,200); tap('Rhythmus',w=2); shot('22_rhythmus',.3); key(4,1); tap('Kalenderwochen'); key(4,1.5); shot('23_kw',.3)
def tree():
    tap('TimeTree',w=2); shot('24_tree',.3); tap('Andere Kalender-App wählen',w=3); shot('25_widgets',1); L([n[0] for n in nodes()][:40]); p=find('Calendar schedule'); 
    if p: tp(*p,3); shot('26_erlauben',.3); tap('Create',w=3); shot('27_widget',1.5)
def ics():
    open('t.ics','w').write('BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Konzert\\, Stadthalle\nDTSTART;TZID=Europe/Vienna:20261230T193000\nDTEND;TZID=Europe/Vienna:20261230T220000\nLOCATION:Wien\nEND:VEVENT\nBEGIN:VEVENT\nSUMMARY:Skitag\nDTSTART;VALUE=DATE:20270102\nDTEND;VALUE=DATE:20270104\nEND:VEVENT\nEND:VCALENDAR\n')
    sp.run(['adb','push','t.ics','/sdcard/Download/t.ics']); tap('Monat'); tap('Einstellungen',w=2); sw(540,1900,540,300,300); sw(540,1900,540,300,300); tap('Kalenderdatei importieren',w=4); tap('Show roots',w=2); tap('Downloads',w=3); shot('28_datei',.3); tap('t.ics',w=3); shot('29_import',.3); tap('Klar (nur auf diesem Handy)',w=3); shot('30_importiert',.2); L(sh("content query --uri content://com.android.calendar/events --projection title:dtstart:dtend:allDay --where \"title like 'Konz%' or title='Skitag'\"").strip()); key(4,1.5); shot('30b',.5)
def erinnern():
    d=int(sh('date +%s').strip())+150; d-=d%60
    sh(f"am start -a android.intent.action.INSERT -t vnd.android.cursor.dir/event -n {lib.P}/.Main --es title Tabletten --el beginTime {d}000 --el endTime {d+900}000"); time.sleep(3); shot('31_von_aussen',.3); tap('Kalender'); tap('Klar (nur auf diesem Handy)'); tap('Erinnerung'); tap('Zum Beginn'); sw(540,1900,540,700,300); tap('Speichern',w=2); key(3,2)
    for _ in range(16):
        time.sleep(15)
        if 'app.klar.kalender' in sh('dumpsys notification | grep "pkg=app.klar.kalender"'): L('ERINNERUNG da',sh('date').strip()); break
    else: L('KEINE ERINNERUNG',sh('dumpsys notification | grep klar').strip()[:300])
    sh('cmd statusbar expand-notifications'); shot('32_nachricht',2); sh('cmd statusbar collapse'); time.sleep(1)
W='Dienstplan'
def monatw():
    global W; W='Monat'; key(3,2); key(3,2); sw(900,2050,150,2050,150,w=1.5); hold(540,2010); texts(); key(4)
def widgets():
    key(3,2); key(3,2); hold(960,1320); shot('33_klar',.5); tap('Widgets',w=3); shot('33b_auswahl',.3); texts()
    for i in range(6):
        p=find('Klar Kalender')
        if p: tp(*p,2.5); shot('33b2',.3); p=find(W,False); break
        sw(540,1900,540,900,300)
    shot('33c',.3)
    if p: tp(*p,3); shot('33d',.5); tap('Create',w=2); shot('33e_widget',2); texts(); L(sh('dumpsys appwidget | grep -A3 app.klar.kalender | head -20'))
def koppeln():
    # Aussehen vom Launcher übernehmen
    sh(f'am start -n {K}/.Settings --es page looks'); time.sleep(3); shot('34_designs',.3); sw(540,1900,540,900,400); tap('Polarnacht',w=3); start(w=4); shot('35_dunkel',1); tap('Dienst',w=2); shot('36_dunkel_dienst',.3); tap('Termine',w=2); shot('37_dunkel_termine',.3); tap('Einstellungen',w=2); shot('38_dunkel_einst',.3)
for f in [erst,daten,blaettern,erinnern,widgets,koppeln]:
    step(f); key(4,.5); key(4,.5); key(4,.5)
    if f not in (widgets,): start(w=2.5)
tap('Monat'); monkey(1,17,1500); sh('am force-stop '+lib.P); monkey(2,199,1500); start(w=3); shot('90_ende'); end()
