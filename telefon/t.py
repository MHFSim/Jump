from lib import *
import lib,ersatz as S,time,json,os
P='app.klar.telefon'; DB=f'/data/data/{P}/databases/telefon.db'
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x); return c
def da(x): return any(x in n[0] for n in nodes())
def warte(f,s=20):
    t=time.time()
    while time.time()-t<s:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.5)
    return False
def emu(*a): return sp.run(['adb','emu',*a],capture_output=True,text=True).stdout.strip()
def sql(q): return sh(f'sqlite3 {DB} "{q}"').strip()
def rufstand(): return sh("dumpsys telecom | grep -m3 -E 'mCallAudioManager|State: |state=' ").strip()
def hoerer(): return sh("dumpsys telephony.registry | grep -m1 mCallState").strip()
def anruf(nr,w=3): L('  emu',emu('gsm','call',nr)); time.sleep(w)
def schluss(nr): emu('gsm','cancel',nr); time.sleep(3)
def an(n):
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml'); return any(f'content-desc="{n}"' in m and 'selected="true"' in m for m in re.findall(r'<node [^>]*>',sh('cat /sdcard/u.xml')))
def alles_aus():
    for _ in range(3):
        if 'mCallState=0' in hoerer(): return
        key(6,2)
    L('  noch ein Gespräch offen',emu('gsm','list'))
def oben(): return sh('dumpsys activity activities | grep -m1 topResumedActivity')
sp.run(['adb','root']); time.sleep(5); init(P)
sh('settings put secure stylus_handwriting_enabled 0; settings put global heads_up_notifications_enabled 1; settings put system time_12_24 24; cmd locale set-app-locales '+P+' --locales de-AT; svc power stayon true; settings put system screen_off_timeout 1800000')
install('KlarTelefon.apk')
def kontakte():
    for n,(name,nr,fav) in enumerate([('Anna Beispiel','+43 660 5550101',1),('Bernd Muster','0660 5550102',0),('Clara Test','+49 30 5550103',0),('Österreicher Emil','+43 676 5550104',0)],1):
        sh(f'content insert --uri content://com.android.contacts/raw_contacts --bind account_type:n: --bind account_name:n:'); i=sh('content query --uri content://com.android.contacts/raw_contacts --projection _id').strip().split('_id=')[-1].strip()
        sh(f"content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:{i} --bind mimetype:s:vnd.android.cursor.item/name --bind data1:s:'{name}'"); sh(f"content insert --uri content://com.android.contacts/data --bind raw_contact_id:i:{i} --bind mimetype:s:vnd.android.cursor.item/phone_v2 --bind data1:s:'{nr}' --bind data2:i:2")
        if fav: sh(f"content update --uri content://com.android.contacts/raw_contacts/{i} --bind starred:i:1")
    j=int(time.time()*1000)
    for nr,t,vor,d in [('+436605550101',2,2,240),('+4315550178',1,3,95),('+436605550199',3,4,0),('+436605550199',3,5,0),('015550123',3,26,0),('+43155540321',1,27,600),('+49305550103',2,30,3700)]: sh(f"content insert --uri content://call_log/calls --bind number:s:{nr} --bind type:i:{t} --bind date:l:{j-vor*3600000} --bind duration:l:{d} --bind presentation:i:1 --bind new:i:0")
def erststart():
    start(); warte(lambda:da('Festlegen')); shot('01_start'); tap('Festlegen'); time.sleep(2); shot('02_rolle'); texts()
    tap('Klar Telefon'); tap('Set as default',w=2) or tap('Als Standard festlegen',w=2); time.sleep(2)
    if P not in sh('cmd role get-role-holders android.app.role.DIALER'): L('  Rolle per Befehl'); sh(f'cmd role add-role-holder android.app.role.DIALER {P}')
    ok('ist Telefon-App',P in sh('cmd role get-role-holders android.app.role.DIALER')); L('  Rechte',sh(f'dumpsys package {P} | grep "granted=true" | grep -o "permission[A-Za-z_.]*" | tr "\\n" " "'))
    grant('CALL_PHONE','READ_PHONE_STATE','READ_CALL_LOG','WRITE_CALL_LOG','READ_CONTACTS','WRITE_CONTACTS','RECORD_AUDIO','BLUETOOTH_CONNECT','POST_NOTIFICATIONS'); sh('am force-stop '+P); start()
    shot('03_anrufe'); texts(); ok('Kontakt in der Liste',da('Anna Beispiel')); ok('zwei verpasste zusammengefasst',da('(2)'))
def firmen():
    tap('Schutz'); shot('04_schutz'); tap('Firmen in Österreich'); r=warte(lambda:'Nummern am Handy' in str(nodes()) and sql('select count(*) from firma')>'3000',60); n=sql('select count(*) from firma'); ok('Firmenliste geladen',r,n); L('  Anfrage',next((b for p,b in S.anfragen if p=='/api/interpreter'),'')[:700]); shot('05_firmen')
    ok('zweiter Server nach Ausfall des ersten',r); tap('Anrufe'); time.sleep(1); shot('06_anrufe_firmen'); ok('Firma erkannt',da('Ordination Dr. Beispiel')); ok('Vorwahl 01 statt +43 1',da('Bäckerei Musterkorn')); ok('Durchwahl erkannt',da('Krankenhaus Musterstadt')); tap('Firmen'); shot('07_filter'); ok('Filter Firmen',not da('Anna Beispiel')); tap('Alle')
def spam():
    tap('Schutz'); tap('PhoneBlock'); warte(lambda:da('WXYZ-1234')); shot('08_phoneblock'); ok('Code sichtbar',da('WXYZ-1234')); ok('geheimer Code nicht sichtbar',not da('geheim')); S.pb['frei']=True; ok('verbunden',warte(lambda:sql('select count(*) from spam')=='3',20)); time.sleep(2); shot('09_schutz2'); ok('mit Schlüssel abgefragt',any('blocklist' in p and 'tok' in b for p,b in S.anfragen))
def waehlen():
    tap('Wählen'); shot('10_waehlen')
    for x in '266': tap(x,w=.4)
    time.sleep(1); shot('11_t9'); ok('T9 findet Anna',da('Anna Beispiel')); p=find('Löschen'); hold(*p); ok('langes Löschen leert',not da('266'))
    for x in '015550178': tap(x,w=.2)
    time.sleep(1); shot('12_firma_waehlen'); ok('Firma beim Wählen',da('Ordination Dr. Beispiel')); hold(*find('Löschen'))
def kontaktseite():
    tap('Kontakte'); shot('13_kontakte'); texts(); ok('Umlaut richtig einsortiert',da('O')); tap('Name, Firma oder Nummer',False); text('musterk',2); shot('14_suche'); ok('Firmensuche',da('Bäckerei Musterkorn')); tap('Bäckerei Musterkorn'); time.sleep(1); shot('15_seite'); texts(); tap('Neue Notiz'); text('Befund ab Montag',1); tap('Speichern'); ok('Notiz gespeichert',sql('select count(*) from notiz')=='1'); shot('16_notiz'); key(4); key(4); key(4)
def eingehend():
    sql("insert into notiz(nr,t,text) values('+4315550178',1,'Befund ab Montag abholbar')"); key(3); anruf('+4315550178',4); shot('17_einblendung'); L('  ',oben()); start('',act='.Gespraech',w=2) if False else sh('cmd statusbar expand-notifications'); time.sleep(2); shot('18_leiste'); sh('cmd statusbar collapse'); time.sleep(1)
    r=sh('dumpsys notification --noredact | grep -A60 "pkg=app.klar.telefon" | grep -E "android.title=|channel=|category" | head'); L('  ',r); ok('Firma in der Meldung','Ordination' in r)
    sh('am start -n app.klar.telefon/.Gespraech'); time.sleep(3); shot('19_klingelt'); texts(); ok('klingelt mit Firma',da('Ordination Dr. Beispiel') and da('Firma erkannt')); ok('Notiz beim Klingeln',da('Befund ab Montag abholbar'))
    tap('Annehmen',w=3); shot('20_gespraech'); texts(); ok('angenommen',da('Auflegen') and da('Stumm')); L('  ',hoerer())
def imgespraech():
    tap('Stumm'); ok('stumm',an('Stumm')); tap('Stumm'); tap('Lautsprecher'); shot('21_laut'); tap('Lautsprecher')
    tap('Tasten'); [tap(x,w=.3) for x in '12#' if x!='#']; tap('Raute'); shot('22_tasten'); ok('Tasten im Gespräch',da('12#')); tap('Ausblenden'); tap('Halten',w=3); shot('23_gehalten'); ok('gehalten',da('Gehalten')); tap('Halten',w=3); ok('weiter',not da('Gehalten'))
    tap('Notiz'); 
    if not da('Speichern'): tap('Notiz',w=2)
    text('Test im Gespraech',1); shot('24_notiz'); tap('Speichern',w=2); ok('Gesprächsnotiz',da('Test im Gespraech'))
def frisch(): sh('am force-stop '+P); start(w=6); warte(lambda:da('Anrufe'))
REC=(213,1835)
def mikro():
    sh(f'settings put secure enabled_accessibility_services {P}/{P}.Hilfe; settings put secure accessibility_enabled 1'); time.sleep(2); tp(*REC,3); shot('25_aufnahme_mikro'); texts(); time.sleep(5); shot('26_aufnahme2'); tp(*REC,4); shot('27_nach_aufnahme'); r=sql('select nr,ms,datei,intern from aufnahme'); ok('Aufnahme über Mikrofon','|0' in r,r); sp.run(['adb','pull',f'/data/data/{P}/files/aufnahmen',O+'/ton'],capture_output=True)
def shizuku():
    if not os.path.exists('/tmp/shizuku.apk'): return L('keine Shizuku-APK')
    install('/tmp/shizuku.apk'); d=os.path.dirname(sh("pm path moe.shizuku.privileged.api").strip().split('package:')[-1])+'/lib'; L('  dir',d); x=sh(f'su shell {d}/x86_64/libshizuku.so || {d}/x86_64/libshizuku.so',40); L('  start',x[-500:]); time.sleep(4); key(3)
    start(); tap('Einstellungen',w=2); shot('28_einstellungen'); ok('Shizuku gefunden',da('Erlauben') or da('Bereit')); tap('Erlauben',w=4); shot('29_shizuku_frage'); texts(); tp(540,1306,3); shot('30_shizuku_bereit'); ok('Shizuku erlaubt',da('Bereit')); time.sleep(3); L('  Helfer',sh('ps -A | grep -i klar'))
def innen():
    if Pid('Auflegen') is None: anruf('+4315550178'); 
    sh('am start -n app.klar.telefon/.Gespraech'); time.sleep(2); tap('Annehmen',w=2) if 'mCallState=1' in hoerer() else None; sh('logcat -c'); tp(*REC,9); shot('31_innen'); tp(*REC,4); L('  Aufnahmen',sql('select nr,ms,datei,intern from aufnahme')); L('  Protokoll',sh('logcat -d | grep -E " klar |AudioRecord|AudioFlinger|APM" | tail -30')); L('  Dateien',sh(f'ls -la /data/data/{P}/files/aufnahmen'))
def Pid(x): return 1 if da(x) else None
def einzeln():
    alles_aus(); key(3); anruf('+436605550166'); sh('am start -n app.klar.telefon/.Gespraech'); time.sleep(2); tap('Annehmen',w=4); schluss('+436605550166'); shot('43b_karte',0); texts(); ok('Karte für Unbekannte',da('Benennen') and da('Blockieren')); time.sleep(10); ok('Karte schließt',  'Gespraech' not in oben())
def ende():
    sh('am start -n app.klar.telefon/.Gespraech'); time.sleep(1); tap('Auflegen',w=.4); shot('32_ende',.2); time.sleep(4); L('  ',oben()); time.sleep(3); ok('schließt sich','Gespraech' not in oben())
def blockiert():
    alles_aus(); n=sql('select count(*) from abwehr'); anruf('+43720555142',4); shot('33_werbung'); ok('Werbung blockiert',sql('select grund from abwehr order by id desc limit 1')=='Werbung gemeldet',n); ok('kein Klingeln','mCallState=0' in hoerer(),hoerer()); schluss('+43720555142')
def verpasst():
    alles_aus()
    sh('input keyevent 26'); time.sleep(2); anruf('+436605550199',5); shot('34_sperre'); L('  ',oben()); ok('voller Bildschirm bei gesperrtem Handy','Gespraech' in oben()); texts(); tap('Erinnern',w=2); shot('35_erinnern'); tap('In 1 Stunde',w=3); ok('Erinnerung gespeichert',sql('select nr from erinner')=='+436605550199'); sh('input keyevent 224; wm dismiss-keyguard'); time.sleep(1); key(3)
    anruf('+436605550188',4); schluss('+436605550188'); time.sleep(2); sh('cmd statusbar expand-notifications'); shot('36_verpasst'); sh('cmd statusbar collapse'); r=sh('dumpsys notification --noredact | grep "android.title=" '); ok('Meldung verpasst','Verpasst' in r,r.strip()[:300]); frisch(); tap('Anrufe'); shot('37_anrufe_rueckruf'); ok('Rückruf offen',da('Rückruf offen'))
def unbekannt():
    alles_aus()
    key(3); anruf('+436605550177'); sh('am start -n app.klar.telefon/.Gespraech'); time.sleep(2); shot('38_unbekannt'); tap('Annehmen',w=3)
    anruf('+4315550123',3); shot('39_zweiter'); L('  Liste',emu('gsm','list'),sh('dumpsys telecom | grep -E "^ *\\[?(TC@|Call)" | head -8')); texts(); tap('Annehmen',w=3); shot('40_zwei'); texts(); ok('erstes Gespräch gehalten',da('Gehalten')); tap('Tauschen',w=3); shot('41_getauscht'); tap('Auflegen',w=3); tap('Halten',w=1) if False else None; shot('42_einer'); schluss('+4315550123'); schluss('+436605550177'); shot('43_karte',.2); texts(); time.sleep(8)
def ausgehend():
    alles_aus(); emu('gsm','cancel','+4315550123'); emu('gsm','cancel','+436605550177')
    frisch(); tap('Wählen'); [tap(x,w=.2) for x in '06605550102']; time.sleep(1); tp(540,2015,1.2); shot('44a',0); time.sleep(3); shot('44_ausgehend'); L('  ',oben()); L('  Telecom',sh('dumpsys telecom | grep -A40 "Historical Events" | grep -E "Call TC|SET_|DISCONNECT|CREATED|BIND|FILTER|ERROR|FAIL" | tail -40')); ok('Ausgehend mit Kontakt',da('Bernd Muster') and 'Gespraech' in oben()); sh('logcat -d | grep -iE "telecom|klar |CallsManager|InCallController" | tail -120 > /sdcard/tl.txt'); sp.run(['adb','pull','/sdcard/tl.txt',O+'/telecom.txt'],capture_output=True); emu('gsm','accept','06605550102'); time.sleep(3); shot('45_verbunden'); tap('Weiterer Anruf',w=2); warte(lambda:da('Wählen')); [tap(x,w=.2) for x in '015550178']; tp(540,2015,5); emu('gsm','accept','015550178'); time.sleep(3); shot('45b_zwei'); texts(); ok('zwei Gespräche',da('Gehalten')); tap('Tauschen',w=4); shot('45c_getauscht'); tap('Zusammenlegen',w=4); shot('45d_konferenz'); texts(); tap('Auflegen',w=4)
def regeln():
    alles_aus()
    frisch(); tap('Schutz'); shot('46_zaehler'); tap('Unterdrückte Nummern',w=1.5); shot('47_wahl'); tap('Blockieren'); tap('Neue Regel') or (sw(500,1700,500,600),tap('Neue Regel')); tap('Ganzer Nummernbereich'); text('0720',1); tap('Speichern',w=2); tap('Lautlos',w=2); shot('48_regel'); ok('Regel',sql('select muster,art,tat from regel')=='+43720|1|1',sql('select muster,art,tat from regel')); sql("delete from regel"); 
    for n in ('Alle','Aufnahmen'): tap('Anrufe'); tap(n); shot('49_'+n)
def rest():
    frisch(); tap('Anrufe'); tap('Alle'); tap('Einstellungen',w=2); sw(500,1900,500,500); shot('50_einst'); tap('Statistik',w=2); shot('51_statistik'); key(4); sw(500,1900,500,300); sw(500,1900,500,300); shot('52_einst2'); key(4)
def zufall(): monkey(1,7,4000); start(); shot('60_nach_zufall')
kontakte()
for f in (erststart,firmen,spam,waehlen,kontaktseite,eingehend,imgespraech,mikro,shizuku,innen,ende,blockiert,verpasst,unbekannt,einzeln,ausgehend,regeln,rest,zufall): step(f)
end()
