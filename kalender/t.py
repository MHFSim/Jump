from lib import *
import lib,json,uuid,urllib.request,ersatz as S
z=S.z; P0='app.klar.kalender'; init(P0); X={}
def call(n,b,t=None):
    r=urllib.request.Request('http://127.0.0.1:4555/api/'+n,json.dumps(b).encode(),{'authorization':'Bearer '+t} if t else {})
    try: return json.loads(urllib.request.urlopen(r,timeout=10).read())
    except urllib.error.HTTPError as e: return {'fehler':e.code,**json.loads(e.read())}
def alle(): return [('Partner' if e['c']==0 else 'privat%d'%e['c'],e['k'],'GELÖSCHT' if e['g'] else e['d'].get('t'),e['by'],e['ed']) for e in sorted(z.e.values(),key=lambda e:e['v'])]
def tag(n=0): return int(sh('date +%s').strip())//86400+n
def neu(t,f,a='s',**x): return {'u':str(uuid.uuid4()),'c':a,'k':'e','d':{'t':t,'a':False,'f':f,'fm':x.get('fm',600),'z':f,'zm':x.get('fm',600)+60,'l':'','n':'','r':x.get('r',''),'e':-1,'c':0,'s':[]},'m':S.now(),'v':0}
def push(*l): return call('sync',{'since':0,'now':S.now(),'push':list(l)},X['anna'])
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def warte(f,s=20):
    t=time.time()
    while time.time()-t<s:
        try:
            if f(): return round(time.time()-t,1)
        except Exception: pass
        time.sleep(.5)
def feld(n):
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml')
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if 'EditText' in a.get('class',''):
            if n==0: b=list(map(int,re.findall(r'\d+',a['bounds']))); return (b[0]+b[2])//2,(b[1]+b[3])//2
            n-=1
    L('KEIN FELD')
def schreib(n,s,leer=False):
    p=feld(n)
    if p: tp(*p,.8); key(123,.2); [key(67,.05) for _ in range(12)] if leer else None; text(s)
def oben(): return P0 in sh('dumpsys activity activities | grep -m1 topResumedActivity')
def zu():
    # Tastatur nur schließen, wenn sie wirklich Platz einnimmt
    x=sh('dumpsys window InputMethod | grep -m1 -E "isVisible|mViewVisibility"')
    if re.search(r'isVisible=true|mViewVisibility=0x0',x) and 'mInputShown=true' in sh('dumpsys input_method | grep mInputShown'): key(4,1)
    if not oben(): L('  App war weg, wieder geholt'); start(w=2)
def vorn(t):
    for n in range(8):
        start(w=4)
        if oben() and find(t): return
        L('  Start',n,sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()[-70:]); time.sleep(4)
def da(x): return any(x in n[0] for n in nodes())
def datei(): return json.loads(sh('cat /data/data/app.klar.kalender/files/termine.json'))
def meldung(t): return t in sh('dumpsys notification --noredact')
sp.run(['adb','root']); time.sleep(5); sh('setprop persist.sys.timezone Europe/Vienna'); sh('service call alarm 3 s16 Europe/Vienna'); sh('settings put system time_12_24 24; settings put secure stylus_handwriting_enabled 0; settings put secure show_ime_with_hard_keyboard 1')
sh('wm density 480'); sh('settings put system font_scale 1.15'); sh('cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3); S.an(); install('alt11.apk','-g'); key(3,2)
def alt():
    for _ in range(8):
        start(w=4)
        if find('Eintragen'): break
        key(4,1); time.sleep(5)
    d=int(sh('date +%s').strip())+7200; d-=d%1800; sh(f"am start -a android.intent.action.INSERT -t vnd.android.cursor.dir/event -n {P0}/.Main --es title Altbestand --el beginTime {d}000 --el endTime {d+3600}000"); time.sleep(3); tap('Fertig',w=3); tap('Neu',w=2); tap('Aufgabe',w=1.5); text('Altaufgabe'); tap('Speichern',w=2); key(3,1)
def anmelden():
    install('KlarKalender.apk','-g'); sh('logcat -c'); vorn('Los geht’s'); shot('01_anmelden',.5); texts(); tap('Los geht’s',w=1.5); shot('02_ohne_name',.2); schreib(0,'Max'); schreib(1,'9999'); shot('03_tastatur',.3); zu(); tap('Los geht’s',w=3); shot('04_falscher_code',.2); ok('falscher Code gemeldet',da('Der Code stimmt nicht')); S.aus(); schreib(1,'1357',True); zu(); tap('Los geht’s',w=4); shot('05_offline',.2); ok('Server weg wird gemeldet',da('nicht erreichbar')); S.an(); tap('Los geht’s',w=5); shot('06_drin',.5); texts(); L(alle()); ok('Altbestand und Aufgabe am Server',len([e for e in alle() if e[2] in ('Altbestand','Altaufgabe') and e[0]=='privat1'])==2); ok('erstes Mitglied verwaltet',z.m[0]['o']); ok('Dienste am Server','TTNNFFFF' in z.m[0]['d'])
def zweite():
    r=call('join',{'name':'Anna','code':'1357'}); X['anna']=r['token']; ok('Anna sieht Dienstplan','TTNNFFFF' in r['plan']); a=neu('Zahnarzt Anna',tag()); X['z']=a['u']; push(a); w=warte(lambda: any(e['t']=='Zahnarzt Anna' for e in datei()['l']),15); ok('kommt live an, Sekunden:',w is not None,w); shot('10_zahl_am_reiter',.6); ok('nicht im privaten Kalender',not da('Zahnarzt Anna'))
def wischen():
    p=find('Monatsansicht'); sh(f'input motionevent DOWN {p[0]} {p[1]+200}'); [sh(f'input motionevent MOVE {p[0]} {p[1]+200-i*60}') for i in range(1,8)]; shot('11_beim_wischen',.1); sh(f'input motionevent UP {p[0]} {p[1]-220}'); shot('12_partner',1); ok('rauf: Partner sichtbar',da('Partner-Kalender') and da('Zahnarzt Anna')); sw(p[0],p[1]-200,p[0],p[1]+300,180,w=1.2); shot('13_privat',.2); ok('runter: wieder privat',da('Privater Kalender')); sw(p[0],p[1]+200,p[0],p[1]-300,180,w=1.2); ok('rauf: Partner',da('Partner-Kalender')); sw(p[0]+300,p[1],p[0]-300,p[1]+20,180,w=1.2); shot('14_naechster_monat',.2); ok('seitlich blättert weiter',da('Januar') or da('Februar')); tap('Heute',w=1.5); tap('Partner-Kalender',w=1.2); ok('Tippen wechselt',da('Privater Kalender')); tap('Privater Kalender',w=1.2)
def eintragen():
    tap('Eintragen',w=1.5); shot('20_auswahl',.3); schreib(0,'Turnen morgen 20 Uhr'); shot('21_schnell',.5); tap('Schnell eintragen',w=3); shot('22_drin',.2); ok('Turnen beim Partner',warte(lambda: any(e[0]=='Partner' and e[2]=='Turnen' for e in alle()),8) is not None); tap('Heute',w=1); tap('Eintragen',w=1.5); tap('Termin',w=2.5); text('Essen'); zu(); shot('23_formular',.3); tap('Partner',w=1.2); shot('24_privat',.3); tap('Fertig',w=3); ok('Essen privat',warte(lambda: any(e[0]=='privat1' and e[2]=='Essen' for e in alle()),8) is not None,alle()[-1]); ok('zeigt danach privat',da('Privater Kalender')); tap('Privater Kalender',w=1.2); tap('Heute',w=1); tap('Eintragen',w=1.5); tap('Aufgabe',w=1.5); text('Milch'); tap('Speichern',w=2.5); shot('25_aufgabe',.2); push(neu('Yoga',tag(3),r='FREQ=WEEKLY',fm=1080)); time.sleep(2)
def neuzugang():
    shot('30_vorher',.3); tap('Neuzugänge',w=2); shot('31_neu',.5); texts(); ok('nur Partner-Einträge',da('Zahnarzt Anna') and da('Turnen') and da('Yoga') and not da('Essen') and not da('Altbestand')); push(neu('Live dazu',tag(1))); ok('erscheint, während Neu offen ist',warte(lambda: da('Live dazu'),12) is not None); shot('32_live',.3); tap('Termine',w=2); shot('33_termine',.3); texts(); tap('Partner-Kalender',w=1.5); shot('34_termine_privat',.3); ok('Altaufgabe da',da('Altaufgabe')); tap('Offen',w=2.5); shot('35_erledigt',.2); ok('erledigt am Server',warte(lambda: any(e['k']=='t' and e['d'].get('x') for e in z.e.values()),8) is not None); tap('Neuzugänge',w=2); shot('36_neu_gelesen',.3)
def urlaub():
    start(w=2); tap('Monat',w=1.5)
    if da('Privater Kalender'): tap('Privater Kalender',w=1.2)
    tap('Heute',w=1); anna=2
    for t,h in (('Elternabend Schule',1080),('Reifen',480),('Frisör',720)): push(neu(t,tag(1),fm=h))
    tap('Eintragen',w=1.5); sw(540,1800,540,1200,300); tap('Urlaub',w=1.5); shot('80_wer',.3); ok('Auswahl der Mitglieder',da('Urlaub für') and da('Anna') and da('Max')); tap('Anna',w=1.5); tap('Heute',w=1.5); shot('81_bis',.3); tap('Heute',w=3); shot('82_urlaub_anna',.3); u=[e for e in z.e.values() if e['d'].get('h')=='U']; ok('Urlaub Anna am Server',warte(lambda: any(e['d'].get('h')=='U' and e['d']['w']==2 and e['c']==0 for e in z.e.values()),8) is not None); ok('mein Dienst unverändert','"U"' not in z.m[0]['d'])
    x=neu('Urlaub Anna',tag(3)); x['d'].update(a=True,z=tag(12),h='U',w=2,fm=0,zm=0); push(x); y=neu('Krank Max',tag(1)); y['d'].update(a=True,h='K',w=1); push(y); time.sleep(3); ok('Eintrag von Anna über mich ändert meinen Dienst nicht','"K"' not in z.m[0]['d'])
    tap('Heute',w=1); tap('Eintragen',w=1.5); sw(540,1800,540,1200,300); tap('Krank',w=1.5); tap('Max',w=1.5); tap('Heute',w=1.5); tap('Heute',w=3); ok('eigener Krankenstand gilt im Dienstplan',warte(lambda: '"K"' in z.m[0]['d'],10) is not None); shot('83_krank',.3); tap('Krank Max',w=1.5); shot('84_blatt',.3); tap('Löschen',w=3); ok('… und ist nach dem Löschen wieder weg',warte(lambda: '"K"' not in z.m[0]['d'],10) is not None); shot('85_wieder',.3)
    tap('Einstellungen',w=2); sw(540,1500,540,1000,400); shot('86_farbe',.3); tap('Orange',w=3) or tap('Türkis',w=3); ok('Farbe am Server',z.m[0].get('col',0)!=0,z.m[0].get('col')); shot('87_farbe',.3); key(4,1.5); shot('88_monat',.5); tap('Neuzugänge',w=2); shot('89_neuzugaenge',.3); tap('Monat',w=1); tap('Partner-Kalender',w=1.5); shot('89b_privat',.3); tap('Privater Kalender',w=1)
def geburtstage():
    d=tag(); L('ohne Plus in Neuzugänge:',not da('Eintragen')); tap('Termine',w=2); ok('kein Anlegen in Termine',not da('Eintragen')); tap('Neuzugänge',w=2); ok('kein Anlegen in Neuzugänge',not da('Eintragen'))
    tap('Geburtstage',w=2); shot('70_leer',.3); ok('leer und kein Anlegen',da('Keine Geburtstage') and not da('Eintragen'))
    def g(t,f,c='s'): x=neu(t,f,c,r='FREQ=YEARLY'); x['d'].update(a=True,c=-1817491); return x
    push(g('Geburtstag Anna',d+12),g('Oma Geburtstag',d-13144+40),g('Geburtstagsfeier Tom',d+12),g('Papa',d+3)); ok('erscheint live',warte(lambda: da('Oma'),12) is not None); tap('Monat',w=1.5); tap('Eintragen',w=1.5); schreib(0,'Geburtstag Paul 3.3.'); shot('71_schnell',.3); tap('Schnell eintragen',w=3); tap('Geburtstage',w=2); shot('72_geburtstage',.4); texts(); ok('eigener dabei, Papa nicht',da('Paul') and not da('Papa')); ok('jährlich',any(e['d'].get('t')=='Geburtstag Paul' and 'YEARLY' in e['d']['r'] for e in z.e.values())); tap('Paul',w=2); shot('73_bearbeiten',.3); key(4,1.5); ok('zurück in Geburtstage',da('Paul')); tap('Monat',w=1)
def aendern():
    tap('Neuzugänge',w=2); tap('Zahnarzt Anna',False,w=2.5); shot('40_bearbeiten',.3); ok('Ersteller steht da',da('von Anna')); schreib(0,'2'); zu(); tap('Fertig',w=3); ok('Änderung am Server',warte(lambda: ('Partner','e','Zahnarzt Anna2',2,1) in alle(),8) is not None,alle()[-1]); push({'u':X['z'],'g':True,'m':S.now(),'v':10**9}); ok('Löschen kommt an',warte(lambda: not any('Zahnarzt' in e['t'] for e in datei()['l']),12) is not None); shot('41_geloescht',.5)
def offline():
    S.aus(); time.sleep(1); tap('Monat',w=1.5)
    if da('Privater Kalender'): tap('Privater Kalender',w=1.2)
    tap('Heute',w=1); tap('Eintragen',w=1.5); schreib(0,'Ohne Netz 23:15'); tap('Schnell eintragen',w=3); time.sleep(7); shot('45_ohne_netz',.2); ok('Pfeil für nicht gesendet',da('Noch nicht gesendet')); S.an(); w=warte(lambda: any(e[2]=='Ohne Netz' for e in alle()),90); ok('nachgeholt, Sekunden:',w is not None,w); time.sleep(2); ok('Pfeil weg',not da('Noch nicht gesendet'))
def hintergrund():
    key(3,2); push(neu('Hallo Hintergrund',tag(2))); sh('cmd jobscheduler run -f app.klar.kalender 1'); w=warte(lambda: meldung('Hallo Hintergrund'),20); ok('Meldung im Hintergrund',w is not None,w); L(sh('dumpsys jobscheduler | grep -A14 "app.klar.kalender/.Abgleich" | grep -iE "PERIODIC|PERSISTED|network" | head -5').strip()); sh('cmd statusbar expand-notifications'); shot('46_meldung',5); sh('cmd statusbar collapse'); sh('am kill app.klar.kalender'); time.sleep(1); L('Prozess',sh('pidof '+P0).strip() or 'beendet'); push(neu('Prozess war weg',tag(2))); sh('cmd jobscheduler run -f app.klar.kalender 1'); ok('… auch wenn die App beendet war',warte(lambda: meldung('Prozess war weg'),20) is not None)
def einst():
    start(w=3); tap('Monat',w=1); tap('Einstellungen',w=2); shot('50_einst',.3); texts(); tap('Umzugscode',w=1.5); shot('51_umzugscode',.3); X['key']=z.m[0]['k']; ok('Umzugscode angezeigt',da(X['key'])); tap('Kopieren',w=1.5); tap('Max',w=1.5); shot('52_name',.3); key(123,.3); text('X'); tap('Speichern',w=3); shot('53_umbenannt',.2); ok('Name geändert',z.m[0]['n']=='MaxX'); sw(540,1800,540,1000,400); shot('54_einst_unten',.3); tap('Dienste für Partner sichtbar',w=3); ok('Dienste verborgen',push()['plan']==''); tap('Dienste für Partner sichtbar',w=3); ok('Dienste wieder da',push()['plan']!=''); sw(540,1700,540,500,400); shot('55_einst_ende',.3)
def umzug():
    n=len(alle()); sh('pm clear app.klar.kalender'); sh('pm grant app.klar.kalender android.permission.POST_NOTIFICATIONS'); vorn('Umzugscode verwenden'); tap('Umzugscode verwenden',w=1.5); schreib(0,X['key'].lower().replace('-','')); zu(); shot('60_umzug',.3); tap('Los geht’s',w=6); shot('61_wieder_da',.3); d=datei()['l']; L([(e['t'],e['p']) for e in d]); ok('alles wieder da, nichts doppelt',len(d)==len([e for e in alle() if e[2]!='GELÖSCHT']) and len(alle())==n,len(d),n)
def partnerin():
    sh('pm clear app.klar.kalender'); sh('pm grant app.klar.kalender android.permission.POST_NOTIFICATIONS'); vorn('Los geht’s'); schreib(0,'Eva'); schreib(1,'1357'); zu(); tap('Los geht’s',w=6); shot('65_eva_privat',.3); d=datei()['l']; ok('Eva sieht nichts Privates',d and all(e['p'] for e in d),len(d)); p=find('Monatsansicht')
    if da('Privater Kalender'): sw(p[0],p[1]+200,p[0],p[1]-300,180,w=1.2)
    shot('66_eva_partner',.3); tap('Eintragen',w=1.5); shot('67_eva_auswahl',.3); key(4,1); tap('Einstellungen',w=2); shot('68_eva_einst',.3); key(4,1.5)
    with S.cv: z.m[-1]['g']=True; z.info=S.nr(); S.cv.notify_all()
    w=warte(lambda: da('Los geht’s'),70); ok('Entfernte landet bei der Anmeldung',w is not None,w); shot('69_entfernt',.3); ok('Partner-Einträge vom Handy weg',len(datei()['l'])==0)
def zufall():
    schreib(0,'Tom'); schreib(1,'1357'); zu(); tap('Los geht’s',w=6)
    for n,x in ((1,7),(2,99),(3,12)):
        start(w=2.5); tap(('Monat','Neuzugänge','Geburtstage')[n-1]); monkey(n,x,1500); L('  pid',sh('pidof '+P0).strip() or 'TOT'); sh('am force-stop '+P0)
    start(w=3); shot('90_ende')
def einlesen():
    sp.run(['adb','push','probe.ics','/sdcard/Download/probe.ics']); sh('content call --uri content://media --method scan_volume --arg external_primary'); time.sleep(3)
    x=sh("content query --uri content://media/external/downloads --projection _id:_display_name"); i=re.search(r'_id=(\d+), _display_name=probe.ics',x).group(1); sh('logcat -c'); L(sh(f"am start -a android.intent.action.VIEW -d content://media/external/downloads/{i} -t text/calendar --grant-read-uri-permission -n {P0}/.Main")); shot('94_direkt',1.5); L('direkt:',sh('logcat -d -s klar | tail -3').strip()[:600]); key(4,1); start(w=2)
    def auf():
        start(w=3); tap('Monat',w=1); tap('Einstellungen',w=2)
        for _ in range(6):
            if find('Sicherung wiederherstellen'): break
            sw(540,1700,540,900,400)
        tap('Sicherung wiederherstellen',w=4); shot('93_dateien',.2); tap('probe.ics',w=4) or L([n[0] for n in nodes()][:30])
    auf(); shot('95_frage',.3); ok('fragt nach dem Kalender',da('3 Termine importieren')); tap('Partner-Kalender',w=4); shot('96_drin',.2); T=lambda: [e for e in z.e.values() if 'Test ' in e['d'].get('t','')]
    ok('3 beim Partner',warte(lambda: len([e for e in T() if e['c']==0])==3,8) is not None); ok('jährlich, ganztägig',len(T())==3 and all(e['d']['r']=='FREQ=YEARLY' and e['d']['a'] for e in T()))
    sh('am force-stop '+P0); auf(); tap('Partner-Kalender',w=3); ok('zweites Mal: nichts doppelt',len(T())==3); tap('Geburtstage',w=2); shot('97_geburtstage',.4); ok('alle in Geburtstage',da('Test Eins') and da('Test Zwei') and da('Test Drei'))
    push(neu('Burzeltag Uwe',tag(5))); ok('Burzeltag wird erkannt',warte(lambda: da('Uwe'),10) is not None)
    tap('Monat',w=2); tap('Eintragen',w=1.5); tap('Termin',w=2.5); text('Geburtstag Ida'); zu(); tap('Fertig',w=3); ok('Formular: Geburtstag wird jährlich',warte(lambda: any(e['d'].get('t')=='Geburtstag Ida' and e['d']['r']=='FREQ=YEARLY' for e in z.e.values()),8) is not None)
    tap('Heute',w=1); tap('Eintragen',w=1.5); schreib(0,'Geburtstagsessen Ida 19 Uhr'); tap('Schnell eintragen',w=3); ok('Essen bleibt einmalig',warte(lambda: any('Geburtstagsessen' in e['d'].get('t','') and e['d']['r']=='' for e in z.e.values()),8) is not None)
for f in (alt,anmelden,zweite,einlesen):
    step(f); init(P0)
start(w=2); monkey(1,5,1500); L('Absturz:',sh('logcat -d -b crash | grep -c "app.klar.kalender"').strip()); end()
