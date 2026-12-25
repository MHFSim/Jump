from lib import *
import lib, datetime, zoneinfo
init('app.klar.wecker'); K='app.klar.launcher'; TZ=zoneinfo.ZoneInfo('Europe/Vienna'); ok=[0,0]
find0=find
def find(t,exact=True):
    for _ in range(2):
        for n,x,y in nodes():
            if (n==t if exact else t in n) and x+y>0: return x,y
        time.sleep(1.5)
    L('NICHT GEFUNDEN',t); return None
lib.find=find
def adb(*a,t=120): return sp.run(['adb',*a],capture_output=True,text=True,timeout=t).stdout
def root(): adb('root'); time.sleep(3); adb('wait-for-device')
def check(n,b,info=''): ok[0 if b else 1]+=1; L('  OK  ' if b else '  FEHLT',n,info)
def now(): return int(sh('date +%s').strip() or 0)
def day(s): return (datetime.datetime.fromtimestamp(s,TZ).date()-datetime.date(1970,1,1)).days
def hm(s): return datetime.datetime.fromtimestamp(s,TZ).strftime('%d.%m. %H:%M:%S')
def klar(n=12): x=[re.sub(r'^\S+ (\S+)\s+\d+\s+\d+ ',r'\1 ',l) for l in sh('logcat -d -s klar').splitlines() if ' klar ' in l]; return x[-n:]
def seen(s): return any(s in l for l in klar(400))
def clear(): sh('logcat -c')
def dumplog(n=14):
    for l in klar(n): L('     |',l[:200])
def wait(s,t):
    for _ in range(int(t/2)):
        if seen(s): return True
        time.sleep(2)
    return False
def alarms():
    """beim System eingeplante Weckzeiten von Klar Wecker"""
    x=sh('dumpsys alarm'); r=set()
    for m in re.finditer(r'RTC_WAKEUP #\d+: Alarm\{[^}]*app\.klar\.wecker\}(.*?)(?=\n\s+(?:RTC|ELAPSED)[A-Z_]* #|\n\n)',x,re.S):
        w=re.search(r'triggerTime=(\S+)|origWhen=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)',m.group(1)); q=re.search(r'Alarm clock:\s*\n\s*triggerTime=(\S+ \S+)',m.group(1)); r.add((q or w).group(1) or w.group(2))
    return sorted(z[:19] for z in r if z)
def settime(s): sh(f'date @{int(s)}'); time.sleep(3)
def alarm(h,m,name='',days='',skip=True): sh(f"am start -a android.intent.action.SET_ALARM -n {lib.P}/.Cmd --ei android.intent.extra.alarm.HOUR {h} --ei android.intent.extra.alarm.MINUTES {m} "+(f"--es android.intent.extra.alarm.MESSAGE '{name}' " if name else '')+(f"--eial android.intent.extra.alarm.DAYS {days} " if days else '')+('--ez android.intent.extra.alarm.SKIP_UI true' if skip else '')); time.sleep(2)
def in_min(n): t=(now()//60+n)*60; d=datetime.datetime.fromtimestamp(t,TZ); return t,d.hour,d.minute
def playing():
    x=sh('dumpsys audio'); return [l.strip()[:170] for l in x.splitlines() if 'USAGE_ALARM' in l and 'state:started' in l]
def zug():
    for _ in range(10):
        if vorne(): break
        time.sleep(1)
    time.sleep(1.5); sw(150,2168,970,2168,500,w=2.5)
def kill(): p=sh('pidof '+lib.P).strip(); sh('kill -9 '+p); time.sleep(1); L('   Prozess',p,'nach kill:',sh('pidof '+lib.P).strip() or 'beendet')
def vorne(): return '.Ring' in sh('dumpsys activity activities | grep -m1 topResumedActivity')
def leer():
    sh('am force-stop '+lib.P); f='/data/user_de/0/app.klar.wecker/shared_prefs/wecker.xml'; sh('rm '+f)
def pref(k,t,v):
    f='/data/user_de/0/app.klar.wecker/shared_prefs/app.xml'; sh('am force-stop '+lib.P); x=sh('cat '+f); x=re.sub(r'\s*<(\w+) name="'+k+r'"[^>]*?(/>|>[^<]*</string>)','',x); x=x.replace('</map>',f'<{t} name="{k}" value="{v}" />\n</map>'); open('p.xml','w').write(x); adb('push','p.xml','/data/local/tmp/p.xml'); sh(f'cat /data/local/tmp/p.xml > {f}'); os.remove('p.xml')

root(); sh('setprop persist.sys.timezone Europe/Vienna'); sh('cmd alarm set-timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna'); sh('settings put system time_12_24 24'); sh('settings put system screen_off_timeout 600000')
install('KlarWecker.apk'); L('Zeit',sh('date').strip(),'Zone',sh('getprop persist.sys.timezone').strip()); L(sh('dumpsys package app.klar.wecker | grep -A1 -E "FOREGROUND|FULL_SCREEN|EXACT" | grep granted').strip())

def erst():
    start(w=5); shot('01_frage',.5); tap('Allow',w=2); shot('02_leer',.5); texts(); check('Vollbild erlaubt','allow' in sh('cmd appops get app.klar.wecker USE_FULL_SCREEN_INTENT') or 'default' in sh('cmd appops get app.klar.wecker USE_FULL_SCREEN_INTENT').lower() or 'No operations' in sh('cmd appops get app.klar.wecker USE_FULL_SCREEN_INTENT'),sh('cmd appops get app.klar.wecker USE_FULL_SCREEN_INTENT').strip())
def dienst():
    tap('Tagdienst wecken',w=2.5); tap('Nachtdienst wecken',w=3); shot('03_dienst',.3); texts(); dumplog(4)
    a=(datetime.date(2026,12,19)-datetime.date(1970,1,1)).days; t0=now(); want=[]
    for k,mi in (('T',330),('N',960)):
        for d in range(day(t0),day(t0)+30):
            s=datetime.datetime.combine(datetime.date(1970,1,1)+datetime.timedelta(d),datetime.time(mi//60,mi%60),TZ).timestamp()
            if 'TTNNFFFF'[(d-a-6)%8]==k and s>t0: want.append(datetime.datetime.fromtimestamp(s,TZ).strftime('%Y-%m-%d %H:%M:%S')); break
    got=alarms(); check('Dienst-Wecker beim System geplant',all(w in got for w in want),f'soll {want} ist {got}'); L(sh('dumpsys alarm | grep -A6 "Next alarm clock"').strip()[:400])
def ausnahme():
    p=find('Nächste 8 Tage'); a=(datetime.date(2026,12,19)-datetime.date(1970,1,1)).days; t=day(now()); i=next(i for i in range(1,8) if 'TTNNFFFF'[(t+i-a-6)%8] in 'TN'); x=int(1080*(.062+(i+.5)*.876/8)); tp(x,p[1],1.5); shot('04_tag',.3); b=alarms(); tap('Nicht wecken',w=2.5); shot('05_ausnahme',.3); c=alarms(); check('Tag auslassen ändert Planung',b!=c,f'{b} -> {c}')
    tp(x,p[1],1.5); tap('Andere Zeit',w=1.5); shot('06_zeit',.3); sw(420,1700,420,1560,300,w=1.5); tap('Fertig',w=2.5); shot('07_andere_zeit',.3); L('   danach',alarms()); tp(x,p[1],1.5); tap('Wie eingestellt',exact=False,w=2); check('Ausnahme zurückgenommen',alarms()==b,str(alarms()))
def wecker():
    alarm(6,45,'Frühstück','2,3,4,5,6'); alarm(9,30,'Medikamente nehmen'); alarm(7,0,'','1,2,3,4,5,6,7',skip=False); time.sleep(1); shot('08_liste',1); sw(540,1900,540,700,300); shot('09_liste_unten',.6); sw(540,700,540,1900,300)
def editor():
    tap('Neuer Wecker',w=2.5); shot('10_neu',.3); texts(); tap('Montag',w=.5); tap('Mittwoch',w=.5); tap('Samstag',w=.5); sw(540,1500,540,700,400); shot('11_neu_unten',.6); tap('Klang',w=3); shot('12_klang',.5); texts(); tap('Morgentau',w=2); check('Hörprobe spielt',bool(playing()),str(playing())); shot('13_klang_wahl',.2); sw(540,1700,540,900,300); shot('13b_system',.5); tap('Fertig',w=1.5); check('Hörprobe endet',not playing()); tap('Schlummern',w=1.5); shot('14_schlummern',.3); tap('5 Minuten',w=1.5); tap('Speichern',w=2.5); shot('15_gespeichert',.1)
    hold(300,1900); shot('16_menue',.3); tap('Löschen',w=1); shot('17_geloescht',.1); tap('Rückgängig',w=1.5); shot('18_zurueck',.1)
def timer():
    tap('Timer',w=2); shot('20_timer',.3); texts(); tap('10 Min',w=3); shot('21_laeuft',.3); sh('cmd statusbar expand-notifications'); shot('22_hinweis',2); sh('cmd statusbar collapse'); time.sleep(1.5)
    for s,n in ((200,'Pizza'),(1500,'Waschmaschine')): sh(f"am start -a android.intent.action.SET_TIMER -n {lib.P}/.Cmd --ei android.intent.extra.alarm.LENGTH {s} --es android.intent.extra.alarm.MESSAGE {n} --ez android.intent.extra.alarm.SKIP_UI true"); time.sleep(1.5)
    tap('Pause',w=1.5); shot('23_mehrere',.5); tap('Neuer Timer',w=1.5); shot('24_neuer_timer',.3); key(4,1.5)
def timerton():
    clear(); sh(f"am start -a android.intent.action.SET_TIMER -n {lib.P}/.Cmd --ei android.intent.extra.alarm.LENGTH 25 --es android.intent.extra.alarm.MESSAGE Tee --ez android.intent.extra.alarm.SKIP_UI true"); time.sleep(2); key(3,1); kill(); key(26,1)
    r=wait('klingelt: Tee',50); time.sleep(3); check('Timer klingelt bei beendeter App',r); check('Timer-Ton läuft',bool(playing()),str(playing())); shot('25_timer_klingelt',.5); dumplog(6); zug(); check('Timer gestoppt',not playing()); shot('26_danach',.5); sh('input keyevent 82'); time.sleep(1)
def stoppuhr():
    start(w=2.5); tap('Stoppuhr',w=2); shot('27_stoppuhr',.2); tap('Start',w=2.3); tap('Runde',w=1.2); tap('Runde',w=3); tap('Runde',w=.5); shot('28_runden',.2); texts(); key(3,1); sh('am force-stop '+lib.P); time.sleep(3); start(w=3); tap('Stoppuhr',w=1.5); shot('29_laeuft_weiter',.2); tap('Stopp',w=1); shot('30_stopp',.2)
def weltuhr():
    tap('Weltuhr',w=2); shot('31_welt',.3); tap('Stadt hinzufügen',w=2.5); shot('32_suche',.3); q=find('Stadt oder Land'); tp(*q,1.5); text('york',1.5); shot('33_york',.3); tap('New York',w=2.5)
    for c in ('Tokio','Sydney','Los Angeles'): tap('Stadt hinzufügen',w=2.5); tp(*q,1); text(c.split()[0].lower(),1.5); tap(c,w=2.5)
    shot('34_staedte',.3); texts(); sw(540,1900,540,800,300); shot('35_unten',.5)
def einst():
    tap('Wecker',w=1.5); tap('Einstellungen',w=2.5); shot('36_einst',.3); texts(); sw(540,1900,540,500,300); shot('37_einst',.8); sw(540,1900,540,500,300); shot('38_einst',.8); sw(540,1900,540,500,300); shot('39_einst',.8)
def klingeln():
    """Bildschirm aus, App beendet"""
    clear(); t,h,m=in_min(2); alarm(h,m,'Aufstehen'); L('   Wecker für',hm(t),'jetzt',hm(now())); key(3,1); kill(); key(223,2); L('   Bildschirm',sh('dumpsys power | grep mWakefulness=').strip())
    r=wait('klingelt: Aufstehen',150) or seen('Aufstehen Heute'); L('   erkannt',hm(now())); time.sleep(4); check('Wecker klingelt bei ausgeschaltetem Bildschirm',r); check('Ton läuft',bool(playing()),str(playing())); w=sh('dumpsys power | grep mWakefulness=').strip(); check('Bildschirm an','Awake' in w,w); top=sh('dumpsys activity activities | grep -m1 topResumedActivity').strip(); check('Klingelbildschirm vorne','.Ring' in top,top[-60:]); check('Vordergrunddienst','isForeground=true' in sh('dumpsys activity services app.klar.wecker/.RingService'),re.sub(r'\s+',' ',sh('dumpsys activity services app.klar.wecker | grep -E "isForeground|types="'))[:160]); shot('40_klingelt',.5); texts(); dumplog(8)
    key(25,3); check('Lautstärketaste schlummert',seen('schlummern') and not playing()); L('   geplant',alarms()); start(w=3); shot('41_schlummert',.3); sh('cmd statusbar expand-notifications'); shot('42_hinweise',2); sh('cmd statusbar collapse'); time.sleep(1)
def schlummern():
    clear(); s=now(); key(3,1); key(223,1); settime(s+9*60-20); r=wait('klingelt: Aufstehen',60); time.sleep(3); check('klingelt nach dem Schlummern wieder',r); shot('43_wieder',.3); zug(); time.sleep(1); check('Wischen stoppt',seen('gestoppt') and not playing()); check('Klingelbildschirm geschlossen','.Ring' not in sh('dumpsys activity activities | grep -m1 topResumedActivity')); dumplog(8); key(224,1); sh('input keyevent 82')
def zugleich():
    clear(); t,h,m=in_min(2); alarm(h,m,'Eins'); alarm(h,m,'Zwei'); key(3,1); settime(t-15); r=wait('klingelt: Eins · Zwei',40); time.sleep(3); check('zwei Wecker zur selben Zeit',r); shot('44_zwei_offen',.5); start(act='.Main',w=4); check('App öffnen zeigt Klingelbildschirm',vorne()); shot('45_zwei',.3); zug(); check('beide gestoppt',not playing()); dumplog(6)
def absturz():
    """Prozess wird beim Klingeln abgeschossen, danach 10 Minuten ohne Reaktion"""
    clear(); t,h,m=in_min(2); alarm(h,m,'Zaeh'); key(3,1); settime(t-10); wait('klingelt: Zaeh',40); time.sleep(3); p=sh('pidof '+lib.P).strip(); sh('kill -9 '+p); time.sleep(12); q=sh('pidof '+lib.P).strip(); check('klingelt nach Abschuss des Prozesses weiter',q!=p and bool(playing()),f'{p} -> {q} {playing()}')
    sh('kill -9 '+q); settime(now()+601); r=wait('keine Reaktion: Zaeh',60); check('nach 10 Minuten von selbst geschlummert',r and not playing()); time.sleep(2); L('   geplant',alarms()); settime(now()+9*60-8); r=wait('klingelt: Zaeh',40); check('klingelt danach noch einmal',r); time.sleep(2); p=sh('pidof '+lib.P).strip(); sh('kill -9 '+p); settime(now()+601); r=wait('verpasst: Zaeh',60); check('danach als verpasst gemeldet',r); sh('cmd statusbar expand-notifications'); shot('46_verpasst',2); sh('cmd statusbar collapse'); dumplog(16)
def vorher():
    clear(); t=(now()//3600+2)*3600; d=datetime.datetime.fromtimestamp(t,TZ); alarm(d.hour,d.minute,'Termin','1,2,3,4,5,6,7'); settime(t-29*60); time.sleep(4); x=sh('dumpsys notification --noredact | grep -E "android.title=|android.text="'); check('Hinweis 30 Minuten vorher',f'Wecker um {d:%H:%M}' in x); sh('cmd statusbar expand-notifications'); shot('47_vorher',2); a=alarms(); tap('Skip') or tap('Überspringen') ; time.sleep(2); sh('cmd statusbar collapse'); L('   vor/nach Überspringen',a,alarms())
def umstellung():
    """Sommerzeit 28.3.2027 und andere Zeitzone"""
    alarm(7,0,'Umstellung','1,2,3,4,5,6,7'); clear(); s=int(datetime.datetime(2027,3,27,22,0,tzinfo=TZ).timestamp()); settime(s); time.sleep(4); start(w=3); L('   Nacht der Zeitumstellung',hm(now())); a=alarms(); L('   ',a); check('7:00 am Umstellungstag',any('2027-03-28 07:00' in x for x in a)); settime(int(datetime.datetime(2027,3,28,6,59,45,tzinfo=TZ).timestamp())); r=wait('klingelt',50); check('klingelt 7:00 Sommerzeit',r,hm(now())); time.sleep(1); zug()
    sh('cmd alarm set-timezone America/New_York'); time.sleep(5); L('   New York',sh('date').strip(),alarms()); check('Zeitzone: neu geplant',seen('TIMEZONE_CHANGED')); sh('cmd alarm set-timezone Europe/Vienna'); time.sleep(4); dumplog(8)
def neustart():
    """Handy mit PIN, Neustart, Wecker vor dem ersten Entsperren"""
    sh('cmd alarm set-timezone UTC'); time.sleep(3); sh('locksettings set-pin 1234'); t=(now()//60+4)*60; h=t//3600%24; m=t//60%60; alarm(h,m,'Gesperrt'); L('   Wecker für',hm(t),'Neustart um',hm(now()),alarms()); sh('sync'); adb('reboot'); time.sleep(8); sp.run(['adb','wait-for-device'],timeout=180)
    for _ in range(90):
        if sh('getprop sys.boot_completed').strip()=='1': break
        time.sleep(2)
    adb('root'); time.sleep(3); sh('settings put global stay_on_while_plugged_in 0'); L('   oben um',hm(now()),'Nutzer',sh('dumpsys activity users | grep -E "State|state"').strip()[:120]); r=wait('klingelt: Gesperrt',240); time.sleep(4); u=sh('dumpsys activity | grep -m3 -iE "mUserLru|RUNNING"').strip()[:200]; L('  ',u); check('klingelt nach Neustart vor dem Entsperren',r and 'RUNNING_LOCKED' in sh('dumpsys activity users')+sh('dumpsys user'),re.sub(r'\s+',' ',' '.join(re.findall(r'(?:State|state)[:=]\s*RUNNING\w*',sh('dumpsys user')+sh('dumpsys activity users'))))[:120]); check('Ton vor dem Entsperren',bool(playing()),str(playing())); check('Vordergrunddienst vor dem Entsperren','isForeground=true' in sh('dumpsys activity services app.klar.wecker')); shot('50_vor_entsperren',.5); dumplog(14); zug(); check('gestoppt',not playing()); shot('51_danach',.5)
    key(224,1); key(82,1); sw(540,1900,540,500,200); text('1234'); key(66,3); sh('locksettings clear --old 1234'); sh('cmd alarm set-timezone Europe/Vienna'); time.sleep(4); L('   nach dem Entsperren',alarms()); start(w=5); shot('52_nach_neustart',.3); shot('52b_nach_neustart',6)
def plan():
    """Dienstplan vom Klar Kalender"""
    f='../kalender/KlarKalender.apk'
    if not os.path.exists(f): L('   kein Kalender im Zweig'); return
    a=alarms(); install(f); clear(); [sh('pm grant app.klar.kalender android.permission.'+x) for x in ('READ_CALENDAR','WRITE_CALENDAR','POST_NOTIFICATIONS')]; sh('am start -n app.klar.kalender/.Main --ei tab 2'); time.sleep(6); tap('Einstellungen',w=2.5); shot('60_kalender',.3); tap('Meine Gruppe',w=1.5); tap('Gruppe B',w=4); b=alarms(); check('Dienstplan vom Kalender übernommen',seen('Dienstplan übernommen') and a!=b,f'{a} -> {b}'); dumplog(6); start(w=3); shot('61_gruppe_b',.3); tap('Einstellungen',w=2); shot('62_mit_kalender',.3)
def dunkel():
    pref('gTone','int',1); pref('preset','int',7); start(w=4); shot('70_dunkel',.3); tap('Timer',w=2); shot('71_dunkel_timer',.3); tap('Stoppuhr',w=2); shot('72_dunkel_stopp',.3); tap('Weltuhr',w=2); shot('73_dunkel_welt',.3); tap('Wecker',w=1.5); tap('Neuer Wecker',w=2); shot('74_dunkel_neu',.3); key(4,1); clear(); t,h,m=in_min(2); alarm(h,m,'Nachtwache'); settime(t-8); wait('klingelt',30); time.sleep(3); shot('75_dunkel_klingelt',.3); zug(); shot('76',.3)
def kacheln():
    pref('gTone','int',3); pref('preset','int',0); f='../kalender/KlarLauncher.apk'
    if not os.path.exists(f): L('   kein Launcher im Zweig'); return
    install(f); sh('appwidget grantbind --package '+K+' --user 0'); sh('cmd role add-role-holder android.app.role.HOME '+K); time.sleep(2); key(3,5); tap('Fertig',w=2)
    for n in ('Uhr','Nächster Wecker'):
        key(3,1.5); hold(540,1800,w=1.5); shot('79_halten',.2); tap('Widgets',w=2.5)
        for _ in range(4): sw(540,1900,540,900,200,w=.5)
        for _ in range(6):
            if [x for x in nodes() if 'Klar Wecker' in x[0]]: break
            sw(540,1900,540,900,300)
        tap('Klar Wecker',exact=False,w=1.5); shot('80_auswahl_'+n[:3],.3); texts(); tap(n+'   ',exact=False,w=4); shot('80b_'+n[:3],.2)
    sh('settings put system screen_brightness 255'); key(3,2); shot('81_widgets',.5); sw(900,1100,150,1100,150,w=2); shot('82_widgets',.5); sw(900,1100,150,1100,150,w=2); shot('83_widgets',.5); L(sh('dumpsys appwidget | grep -E "app.klar.wecker"').strip()[:400])
A=lib.A
UI=[erst,dienst,ausnahme,editor,timerton,kacheln,neustart,klingeln,schlummern]
TON=[erst,dienst,neustart,klingeln,schlummern,zugleich,absturz,vorher,umstellung,plan,dunkel]
for f in (UI if A=='36' else TON):
    if f in (klingeln,zugleich,absturz,vorher,umstellung,neustart): leer(); start(w=3); tap('Tagdienst wecken',w=1.5)
    step(f)
    if f is not klingeln: key(4,.3); key(4,.3); start(w=3.5)
clear(); monkey(1,7,1200); sh('am force-stop '+lib.P); monkey(2,99,1200); start(w=3); shot('90_ende'); x=sh('logcat -d -b crash'); check('kein Absturz','app.klar.wecker' not in x,x[:1500]); L('ERGEBNIS',ok[0],'erfüllt,',ok[1],'nicht'); end()
