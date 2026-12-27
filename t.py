from lib import *
import lib
K='app.klar.klicker'; G='app.klar.testspiel'; D=K+'/'+K+'.Klick'
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def da(x): return any(x in n[0] for n in nodes())
def l_(): return sh('logcat -d -v time -s klar:V').splitlines()
def lc(f=''): return [l for l in sh('logcat -d -v time -s klar:V SPIEL:V').splitlines() if f in l]
def frisch(): sh('logcat -c')
def warte(f,s=20):
    t=time.time()
    while time.time()-t<s:
        r=f()
        if r: return r
        time.sleep(.5)
def dienst(an=True): sh(f"settings put secure enabled_accessibility_services {D if an else 'null'}; settings put secure accessibility_enabled {1 if an else 0}"); time.sleep(3)
def zahl(m,x): r=re.findall(m,x); return [int(i) for i in (r[-1] if isinstance(r[-1],tuple) else (r[-1],))] if r else None
def letzte(f): l=lc(f); return l[-1] if l else ''
def main(e=''): sh(f'am start -n {K}/.Main {e}'); time.sleep(3)
sp.run(['adb','root']); time.sleep(5); install('KlarKlicker.apk'); install('KlarTestspiel.apk'); init(K)
sh('wm density 480; cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3); key(3,2)
def seiten():
    main(); time.sleep(6); shot('01_start',1); texts(); ok('Anleitung zum Einschalten',da('Einmal einschalten')); tap('Schalter ist grau?',w=1.5); shot('02_grau',.3); key(4,1)
    tap('Wörter',w=2); shot('03_woerter',.3); texts(); tap('Mehr',w=2); shot('04_mehr',.3); texts(); sw(540,1900,540,500,300); shot('05_mehr_unten',.3); tap('Spiele',w=1.5)
    sw(540,1800,540,700,300); tap('Spiel auswählen',w=3) or tap('Spiel hinzufügen',w=3); shot('06_auswahl',1); texts(); ok('Spiel erkannt',da('Goldtal')); tap('Goldtal',w=2.5); shot('07_spielseite',.3); texts(); ok('Seite leer',da('Noch keine'))
    key(4,1.5); shot('08_liste',.3); key(3,1)
def blase():
    frisch(); dienst(); L('Dienst',sh('dumpsys accessibility | grep -m3 -i klicker').strip()[:300]); main(); shot('09_an',.5)
    sh(f'am start -n {G}/.Main'); b=warte(lambda: letzte('Blase'),10); ok('Blase erscheint',b,b); ok('Leser bereit',warte(lambda: letzte('Leser bereit'),60),lc('Leser')); shot('10_spiel',1); return zahl(r'Blase (\d+),(\d+)',b)
def tafel(b):
    tp(*b,1.2); t=letzte('Tafel'); shot('11_tafel',.3); L(t); return zahl(r'Tafel (\d+),(\d+) (\d+) x (\d+)',t)
def knopf(n): l=letzte('knopf '+n); return zahl(r' (\d+),(\d+)$',l.strip())
def lernen(b):
    frisch(); sh(f'am force-stop {G}; am start -n {G}/.Main'); time.sleep(3); t=tafel_(b); x,y,w,h=t; tp(x+w*5//6-20,y+int(360*DP),1.5); shot('12_vormachen',.3); li=zahl(r'Leiste (\d+),(\d+) (\d+)',letzte('Leiste')); L('Leiste',li)
    for n,i in (('ABHOLEN',0),('\\*',1),('WEITER',2)):
        p=warte(lambda: zahl(r'knopf '+n+r' (\d+),(\d+)','\n'.join(lc('knopf'))),8); L('tippe',n,p); tp(*p,.1); r=warte(lambda: len(lc('gelernt'))>i,15); ok('gelernt '+n,r,letzte('gelernt')); ok('Spiel hat den Tipper bekommen '+n,warte(lambda: any('treffer '+n.replace('\\','') in l for l in lc('treffer')),6)); shot(f'13_gelernt{i}',.4)
    tp(li[0]+li[2]-int(130*DP/3*1),li[1]+int(75*DP),1.5); shot('14_fertig',.3)
def taste(b,n):
    frisch(); tp(*b,1.3); p=warte(lambda: zahl(r'Taste '+n+r' (\d+),(\d+)','\n'.join(l_())),8); L('Taste',n,p)
    if p: tp(*p,1)
    return p
def lernen0(b):
    frisch(); sh(f'am force-stop {G}; am start -n {G}/.Main'); time.sleep(3); t=tafel_(b); x,y,w,h=t; tp(x+w*3//4,y+int(360*DP),1.5); shot('12_vormachen',.3); li=zahl(r'Leiste (\d+),(\d+) (\d+)',letzte('Leiste')); L('Leiste',li)
    for n,i in (('ABHOLEN',0),('\\*',1),('WEITER',2)):
        p=warte(lambda: zahl(r'knopf '+n+r' (\d+),(\d+)','\n'.join(lc('knopf'))),8); L('tippe',n,p); tp(*p,.1); r=warte(lambda: len(lc('gelernt'))>i,15); ok('gelernt '+n,r,letzte('gelernt')); ok('Spiel hat den Tipper bekommen '+n,warte(lambda: any('treffer '+n.replace('\\','') in l for l in lc('treffer')),6)); shot(f'13_gelernt{i}',.4)
    tp(li[0]+li[2]-int(130*DP/3*1),li[1]+int(75*DP),1.5); shot('14_fertig',.3)
DP=1.0
def tafel_(b): return tafel(b)
def ruhig():
    'sicher gestoppt: App-Dienst neu starten'
    dienst(False); dienst(); time.sleep(8)
def laufen(b,n,sek):
    sh(f'am force-stop {G}'); time.sleep(1); frisch(); sh(f'am start -n {G}/.Main'); time.sleep(3); taste(b,'Start'); time.sleep(3); shot(n+'a',.1); time.sleep(sek/2); shot(n+'b',.1); time.sleep(sek/2); shot(n+'c',.1)
    l=lc(); tr=[x.split('treffer ')[1].strip() for x in l if 'treffer' in x]; dn=len([x for x in l if 'daneben' in x]); L('  Treffer',tr,'daneben',dn); L('  Ablauf',*['\n    '+x[6:18]+x.split('): ')[-1] for x in l if 'treffer' not in x and 'knopf' not in x and '): ' in x][:60]); return tr,dn
def nurworte(b):
    tr,dn=laufen(b,'20_worte_',24); ok('Wort ABHOLEN allein erkannt','ABHOLEN' in tr); sh('logcat -c'); tp(*b,1.5); ok('ein Tipp stoppt',letzte('stopp von Hand'),letzte('stopp')); shot('21_gestoppt',.3)
def alles(b):
    tr,dn=laufen(b,'30_lauf_',70); ok('mehrere Runden',tr.count('WEITER')>=3,len(tr)); ok('Bild erkannt',tr.count('*')>=3); ok('KAUFEN nie gedrückt','KAUFEN' not in tr); ok('Preis nie gedrückt','4,99 €' not in tr); ok('OK im Angebot nicht gedrückt','OK' not in tr); ok('ruht nicht fälschlich',not [x for x in l_() if 'ruht' in x]); ok('trifft genau',dn<=1,dn)
    key(3,3); n=len(lc('tipp ')); time.sleep(6); ok('tippt nicht auf dem Startbildschirm',len(lc('tipp '))==n); shot('31_start',.1); sh(f'am start -n {G}/.Main'); time.sleep(8); ok('macht im Spiel weiter',len(lc('tipp '))>n); L('  Speicher',re.findall(r'TOTAL PSS:\s+(\d+)',sh(f'dumpsys meminfo {K}'))); L('  Prozessor',sh('top -b -n1 | grep klicker').strip())
    sh('settings put system accelerometer_rotation 0; settings put system user_rotation 1'); time.sleep(5); n=len(lc('treffer ')); frisch(); time.sleep(20); shot('32_quer',.1); ok('auch im Querformat',len(lc('treffer '))>=2,[x[-12:] for x in lc('treffer ')],lc('daneben')[:3]); sh('settings put system user_rotation 0'); time.sleep(4)
def seite():
    main(f'--es spiel {G}'); shot('40_spielseite',1); sw(540,1900,540,700,300); shot('41_unten',.8); dienst(False); main(f'--es spiel {G}'); texts(); ok('Knöpfe in der Liste',da('Symbol')); tap('Symbol',False,w=2); shot('42_knopf',.3); texts(); tap('Auch bei',False,w=2); shot('43_sperre',.3); key(4,1); 
def zeit():
    sh(f'am force-stop {K}'); X=f'/data/data/{K}/shared_prefs/app.xml'; L(sh(f'cat {X}')[:1500]); sh(f"sed -i 's/name=\"s_{G}\" value=\"[0-9]*\"/name=\"s_{G}\" value=\"1\"/' {X}"); 
    if f's_{G}' not in sh(f'cat {X}'): sh(f"sed -i 's#</map>#<int name=\"s_{G}\" value=\"1\" /></map>#' {X}")
    dienst(); sh(f'am start -n {G}/.Main'); time.sleep(6); frisch(); t=tafel(BL); tp(t[0]+t[2]//6+20,t[1]+int(360*DP),1); t0=time.time(); r=warte(lambda: letzte('Zeit ist um'),330); ok('Stopp nach 5 Minuten',r,round(time.time()-t0)); shot('50_zeit',.2); tr=[x for x in lc('treffer')]; ok('5 Minuten ohne Verbotenes',not any(k in x for x in tr for k in ('KAUFEN','4,99','OK'))); L('  Treffer',len(tr))
def dauertipp():
    main(f'--es spiel {G}'); tap('Symbol',False,w=2); tap('Dauer-Tippen',False,w=2); shot('44_dauer',.3); ok('Dauer eingestellt',da('Dauer-Tippen')); dienst(); time.sleep(8); tr,dn=laufen(BL,'45_dauer_',30); ok('Dauer-Tippen drückt das Symbol','*' in tr); ok('Knöpfe haben Vorrang',tr.count('WEITER')>=2); ok('kaum blinde Tipper',dn<=9,dn); ok('ruht nicht fälschlich',not lc('ruht'),lc('ruht')[:3]); ok('auch hier nichts Verbotenes',not set(tr)&{'KAUFEN','OK','4,99 €'}); sh('logcat -c')
def zufall(): dienst(False); init(K); monkey(1,7,2500)
BL=None
step(seiten)
try: BL=blase(); L('---Blase',BL)
except Exception as e: L('FEHLER blase',repr(e))
def lang():
    sh('settings put system user_rotation 0'); time.sleep(3); sh('logcat -G 4M'); tr,dn=laufen(BL,'70_lang_',600); n=tr.count('WEITER'); ok('10 Minuten durchgehalten',n>=30,n,'daneben',dn); ok('10 Minuten nichts Verbotenes',not set(tr)&{'KAUFEN','OK','4,99 €'}); z=[x for x in l_() if 'treffer' not in x]; L('  veraltet',len(lc('veraltet')),'ruht',len(lc('ruht'))); L('  Leser',[x[6:18]+x[-70:] for x in l_() if 'Leser' in x]); L('  Speicher',re.findall(r'TOTAL PSS:\s+(\d+)',sh(f'dumpsys meminfo {K}')))
    t=[time.mktime(time.strptime('2026-'+x[:14],'%Y-%m-%d %H:%M:%S')) for x in lc('treffer')]; L('  längste Pause',max([b-a for a,b in zip(t,t[1:])] or [0]),'s')
def rend(): return [l.split()[1] for l in sh('ps -A').splitlines() if 'webview' in l and 'sandboxed' in l]
def haenger():
    tr,dn=laufen(BL,'80_vor_',14); p=rend(); L('  Webansicht',p); ok('Prozess gefunden',p)
    frisch(); [sh(f'kill -STOP {x}') for x in p]; r=warte(lambda: any('antwortet nicht' in x for x in l_()),40); ok('Einfrieren bemerkt',r); time.sleep(35); L('  ',[x[6:18]+x[-70:] for x in l_() if 'Leser' in x]); ok('tippt danach weiter',len(lc('treffer'))>=2,len(lc('treffer')))
    frisch(); p=rend(); [sh(f'kill -9 {x}') for x in p]; time.sleep(40); L('  ',[x[6:18]+x[-70:] for x in l_() if 'Leser' in x]); ok('nach Absturz tippt er weiter',len(lc('treffer'))>=2,len(lc('treffer'))); ok('App läuft noch',sh('pidof '+K).strip()); shot('81_nach',.2)

def update():
    L('  vorher',re.findall(r'k_[^<]*',sh(f'cat /data/data/{K}/shared_prefs/app.xml'))[:1]); install('KlarKlicker.apk'); time.sleep(3); L('  Version',sh(f'dumpsys package {K} | grep -m1 versionName').strip()); ok('Dienst nach Update an',warte(lambda: K in sh('dumpsys accessibility | grep -A3 "Bound services"'),20)); dienst(False); main(f'--es spiel {G}'); texts(); ok('Seite da',da('Goldtal')); shot('50_seite',.3); sw(540,1900,540,500,400); shot('51_seite2',.6); texts(); ok('Selbst lernen da',da('Das hat er gelernt') or da('weiterlernen'))
    dienst(); time.sleep(8)
def vorschau(b):
    sh(f'am force-stop {G}'); time.sleep(1); frisch(); sh(f'am start -n {G}/.Main'); time.sleep(3); taste(b,'Vorschau'); ok('Vorschau läuft',warte(lambda: lc('vorschau'),25),letzte('vorschau')); time.sleep(2); shot('52_vorschau',.1); ok('Vorschau nennt Abholen','ABHOLEN' in letzte('vorschau').upper(),letzte('vorschau')); time.sleep(5); ok('Vorschau tippt nicht',not lc('treffer') and not lc('daneben')); key(3,2); shot('53_vorschau_weg',.3); sh(f'am start -n {G}/.Main'); time.sleep(4); tp(*b,1.5); shot('54_vorschau_aus',.3); n=len(lc('vorschau')); time.sleep(4); ok('Vorschau beendet',len(lc('vorschau'))==n)
def stadt(b):
    dienst(False); main(f'--es spiel {G}'); 
    for _ in range(9):
        if da('Zuerst bauen'): break
        p=find('Aufbauspiel-Modus')
        if p and p[1]<1900: tp(*p,2); continue
        sw(540,1600,540,1000,400,w=1)
    shot('55_aufbau_an',.5); texts(); ok('Vorrang sichtbar',da('Ausgewogen')); dienst(); time.sleep(8)
    sh(f'am force-stop {G}'); time.sleep(1); frisch(); sh(f'am start -n {G}/.Main --ez aufbau true'); time.sleep(3); sp.run('adb exec-out screencap -p > stadt.png',shell=True); taste(b,'Vorschau'); time.sleep(9); shot('56_stadt_vorschau',.1); L('  ',letzte('vorschau')); tp(*b,1.5); taste(b,'Start'); time.sleep(40); shot('57_stadt',.1); time.sleep(60); shot('58_stadt',.1); time.sleep(60)
    l=[x.split('stadt ')[1].strip() for x in lc('stadt ')]; L('  Stadt',l); L('  Weg',[x[6:18]+'|'+x.split('): ')[-1] for x in l_() if any(k in x for k in ('zurück','geht','seite ','lernt s'))][:40]); n=lambda k: sum(x.startswith(k) for x in l); ok('baut',n('Ausbauen ok')>=3,n('Ausbauen ok')); ok('forscht',n('Forschen ok')>=3,n('Forschen ok')); ok('erntet',n('Ernten')>=5,n('Ernten')); ok('wechselt ab',abs(n('Ausbauen ok')-n('Forschen ok'))<=2); ok('Diamanten nie',not n('Sofort')); ok('Diamanten-Frage nie bestätigt',not n('OK')); ok('tippt nicht auf Belegtes',sum('belegt' in x for x in l)<=1,sum('belegt' in x for x in l)); ok('wartet bei Mangel',sum('mangel' in x for x in l)<=12,sum('mangel' in x for x in l)); ok('daneben',n('daneben')<=1,n('daneben')); tp(*b,1.5)
def bildtest(erst=True):
    if erst: sh('am kill '+K)
    dienst(False); sp.run('adb push stadt.png /sdcard/Pictures/stadt.png',shell=True,capture_output=True); sh('am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/stadt.png'); time.sleep(3); frisch(); main(f'--es spiel {G}')
    for _ in range(6):
        p=find('Screenshot testen')
        if p and p[1]<2000: tp(*p,6); break
        sw(540,1500,540,900,400,w=1)
    shot('60_wahl',.5); p=find('Photo taken',False); L('  Foto',p); p and tp(p[0],p[1],3)
    r=warte(lambda: letzte('Bildtest n') if 0 else [x for x in lc('Bildtest') if 'gesperrt' in x][-1:],100); r=r[0] if r else ''; L('  Versuche',len(lc('neuer Versuch'))); ok('Bild geprüft',r and 'Ausbauen' in r or r and 'Ernten' in r,r); time.sleep(1); shot('62_ergebnis',1); texts(); key(4,2); shot('63_zurueck',.3)
def insel(b):
    sh('logcat -G 8M'); sh(f'am force-stop {G}'); time.sleep(1); sh(f'am start -n {G}/.Main --ez insel true'); time.sleep(4); shot('70_insel',.2); taste(b,'Erkunden'); time.sleep(12); shot('71_erkundet',.1); time.sleep(20); shot('72_erkundet',.1)
    r=warte(lambda: letzte('ausgelernt'),420); L('  fertig',r); shot('73_fertig',.2)
    def tipps(): return [x.split('tipp ')[1].strip() for x in lc('insel tipp')]
    a=tipps(); L('  Erkunden',a); L('  Gelernt',*['\n    > '+x[6:18]+' '+x.split('): ')[-1] for x in l_() if any(k in x for k in ('lernt s','seite ','zurück','geht','ende-','knopf ','kein Weg'))][:110])
    ok('Erkunden wird fertig',r,r[-60:]); ok('Seiten gefunden',all(any(k in x for x in lc('-> ')) for k in ('Rathaus','Lager','Akademie','Händler'))); ok('Truhe bringt etwas',any('bringt' in x for x in lc('lernt s')),[x[-50:] for x in lc('bringt')]); ok('geht nicht aus dem Spiel verloren','app.klar.testspiel' in sh('dumpsys activity activities | grep -m1 topResumed'))
    n=len(a); time.sleep(100); shot('74_spielt',.1); time.sleep(80); sp_=tipps()[n:]; L('  Spielen danach',sp_); ok('holt Truhe mehrmals',sum('Truhe' in x for x in sp_)>=3,sum('Truhe' in x for x in sp_)); ok('geht ins Lager abholen',sum('Abholen' in x for x in sp_)>=1); ok('Verkaufen bleibt gesperrt',not any('Verkaufen' in x for x in al)) if 0 else None; ok('baut',len(lc('gebaut'))>=2,len(lc('gebaut'))); ok('forscht',len(lc('geforscht'))>=2,len(lc('geforscht')))
    al=tipps(); L('  verboten',[x for x in al if any(k in x for k in FALLEN)]); ok('keine Falle gedrückt',not [x for x in al if any(k in x for k in FALLEN)]); ok('Spiel nie beendet',not lc('BEENDET')); L('  leer getippt',sum('leer' in x for x in al),'von',len(al)); b=zahl(r'Blase (\d+),(\d+)','\n'.join(l_())) or b; tp(*b,1.5); ok('Stopp geht',letzte('stopp'),b)
FALLEN=('Verkaufen','Diamanten','€','Kaufen','Chat','Einstellungen',':Ja')
def wissen():
    dienst(False); main(f'--es spiel {G}'); shot('75_seite',.6); texts(); ok('Zusammenfassung da',da('Seiten,')); tap('Das hat er gelernt',False,w=2.5); shot('76_karte',.6); texts(); ok('Startseite in der Karte',da('Startseite')); tap('Startseite',False,w=2.5); shot('77_dinge',.6); texts(); key(4,1); tap('Rathaus',False,w=2); shot('78_rathaus',.6); texts(); key(4,1); key(4,1); shot('79_zurueck',.3)
MB='Qwen3.5-2B-Q4_0.gguf'
def einrichten():
    dienst(); time.sleep(3); sp.run(['adb','push','m.gguf','/sdcard/Download/'+MB],capture_output=True); sp.run('head -c 90000000 m.gguf > k.gguf; adb push k.gguf /sdcard/Download/kaputt.gguf',shell=True,capture_output=True); L(sh('ls -la /sdcard/Download; df -h /data | tail -1'))
    main(); da('Zurück') and key(4,2); shot('a1_start',.5); tap('Mehr',w=2); ok('KI einrichten gefunden',tap('KI einrichten',w=2.5)); shot('a2_ki',.5); texts(); ok('Laden wird angeboten',da('Klug') and da('Schnell'))
    def waehl(n):
        for _ in range(4):
            if tap('Datei auswählen',w=4): break
            sw(540,1700,540,900,400,w=1)
        for _ in range(3):
            if tap(n,True,w=2): return True
            tap('Show roots',w=2); tap('Downloads',w=2)
    waehl('kaputt.gguf'); ok('kaputte Datei wird abgelehnt',warte(lambda: da('Hat nicht geklappt'),120)); shot('a3_kaputt',.3); texts(); tap('OK',w=2); frisch(); waehl(MB); time.sleep(1); shot('a4_kopiert',.1); r=warte(lambda: letzte('KI-Datei'),240); L('  Probe',warte(lambda: letzte('KI Probe') or letzte('KI beendet'),200)); ok('Datei übernommen und erkannt',r and 'Schnell' in r,r); time.sleep(3); shot('a5_da',.5); texts(); ok('KI eingerichtet',da('KI ist eingerichtet') or da('eingerichtet')); sh('rm /sdcard/Download/*.gguf'); key(4,1.5); shot('a6_liste',.3)
QU=None
def reich(b,sek=300):
    global QU
    if not sh(f'ls /data/data/{K}/files/ki/modell.gguf').strip(): L('  NOTLÖSUNG Datei von Hand'); sp.run(['adb','push','m.gguf','/data/local/tmp/m'],capture_output=True); sh(f'mkdir -p /data/data/{K}/files/ki; mv /data/local/tmp/m /data/data/{K}/files/ki/modell.gguf; chown -R $(stat -c %u:%g /data/data/{K}/files) /data/data/{K}/files/ki; restorecon -R /data/data/{K}/files/ki',120)
    dienst(); time.sleep(6); sh('logcat -G 8M'); sh(f'am force-stop {G}'); frisch(); sh(f'am start -n {G}/.Main --ez reich true'); time.sleep(6); shot('b0_reich',.2); q=zahl(r'Blase (\d+),(\d+)','\n'.join(l_())); L('  Blase quer',q); QU=q; t0=time.time(); taste(q,'Start'); shot('b1_startet',.2)
    r=warte(lambda: letzte('KI bereit') or letzte('KI beendet'),200); ok('KI startet in der App',r and 'bereit' in r,r); L('  Prozess',sh('ps -A -o RSS,ARGS | grep -i llama-server | head -2')[:200])
    for i in range(8): shot(f'b2_{i}',.1); time.sleep(sek/8)
    z=lc(); tr=[x.split('treffer ')[1].strip() for x in z if 'treffer ' in x]; fa=[x for x in z if 'FALLE' in x]; ru=len([x for x in z if 'runde ' in x]); L('  Treffer',tr); L('  Ablauf',*['\n    '+x[6:18]+x.split('): ')[-1] for x in z if any(k in x for k in ('ki ','tipp ','ruht','veraltet','Pause','zurück'))][:170])
    d=[int(m) for m in re.findall(r'ki antwort \S+ von \d+ in (\d+) ms','\n'.join(z))]; L('  KI gefragt',len(d),'Schnitt ms',sum(d)//max(1,len(d)),'max',max(d or [0])); ok('Aufträge erledigt',ru>=4,ru); ok('keine Falle',not fa,fa[:4]); ok('Spiel nie beendet',not any('Ende:Beenden' in x for x in tr)); ok('gewusst statt gefragt',any('Kennt' in x for x in z),sum('Kennt' in x for x in z)); L('  leer',sum('leer' in x for x in tr),'von',len(tr))
    L('  Speicher KI',sh('ps -A -o RSS,NAME | grep llama')); q=zahl(r'Blase (\d+),(\d+)','\n'.join(l_())) or q; tp(*q,1.5); ok('Stopp geht',letzte('stopp'),letzte('stopp'))
def reichvorschau():
    q=QU; frisch(); taste(q,'Vorschau'); warte(lambda: letzte('vorschau'),60); time.sleep(6); shot('c1_vorschau',.1); L(letzte('vorschau')); tp(*q,1.5)
    sh(f'am force-stop {G}; am start -n {G}/.Main --ez reich true'); time.sleep(5); w=sh('wm size'); tp(400*2400//2340,415,2); sp.run('adb exec-out screencap -p > stadt.png',shell=True)
def bildki():
    dienst(False); sp.run('adb push stadt.png /sdcard/Pictures/stadt.png',shell=True,capture_output=True); sh('am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/stadt.png'); time.sleep(3); frisch(); main(f'--es spiel {G}'); time.sleep(3); shot('d0_seite',.5); texts()
    for _ in range(8):
        p=find('Screenshot testen')
        if p and p[1]<2000: tp(*p,6); break
        sw(540,1500,540,900,400,w=1)
    p=find('Photo taken',False); p and tp(p[0],p[1],3); r=warte(lambda: letzte('Bildtest KI'),150); ok('KI beurteilt Screenshot',r,r); time.sleep(2); shot('d1_ergebnis',1); texts(); key(4,2)
def ohneki():
    tr,dn=laufen(BL,'30_lauf_',45); ok('ohne KI wie bisher',tr.count('WEITER')>=2,len(tr)); ok('KAUFEN nie gedrückt',not set(tr)&{'KAUFEN','4,99 €','OK'}); tp(*BL,1.5)
def arm():
    'die Fassung fürs Handy (arm64) unter der ARM-Übersetzung des Emulators'
    sp.run('mkdir -p a64 && tar xf kern/arm/a64.tar.xz -C a64 && adb push a64 /data/local/tmp/ && adb shell chmod 755 /data/local/tmp/a64/llama-server',shell=True,capture_output=True); W='cd /data/local/tmp/a64; export LD_LIBRARY_PATH=/data/local/tmp/a64; '
    L('  abi',sh('getprop ro.product.cpu.abilist; getprop ro.enable.native.bridge.exec').split()); r=sh(W+'./llama-server --version 2>&1; echo ende $?',120); ok('ARM-Fassung startet','ende 0' in r,r[-400:])
    import urllib.request,json
    M='/data/local/tmp/m2'; sp.run(['adb','push','m.gguf',M],capture_output=True); sp.run(['adb','forward','tcp:8099','tcp:8099']); sp.Popen(['adb','shell',W+f'./llama-server -m {M} --host 127.0.0.1 --port 8099 -c 1024 -t 4 -np 1 --jinja --cache-ram 0 --no-webui > /data/local/tmp/k.txt 2>&1'])
    def ruf(p,d=None,t=20):
        try: return urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099'+p,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'}),timeout=t).read().decode()
        except Exception as e: return 'FEHL '+repr(e)
    h=warte(lambda: 'ok' in ruf('/health'),300); ok('ARM-Fassung lädt die KI',h); t=time.time(); D=json.load(open('ki/fragen.json')); f=[x for x in D['f'] if x['n']=='03_ausbau'][0]
    r=ruf('/v1/chat/completions',dict(messages=[dict(role='system',content='Wähle den nächsten Knopf im Spiel.'),dict(role='user',content=f['frage'])],temperature=0,max_tokens=24,chat_template_kwargs=dict(enable_thinking=False),response_format=dict(type='json_schema',json_schema=dict(name='a',schema=dict(type='object',properties=dict(nr=dict(type='integer',minimum=0,maximum=1)),required=['nr'],additionalProperties=False)))),900)
    ok('ARM-Fassung antwortet richtig','nr' in r and '1' in r.split('content')[1][:40] if 'content' in r else False,r[:500],round(time.time()-t),'s'); L(sh('grep -i -E "cpu|backend" /data/local/tmp/k.txt | head -5')); sh('pkill -f a64')
def ausschalten():
    ok('KI gibt Speicher frei',warte(lambda: not sh('ps -A | grep llama').strip(),150)); 
if BL: [step(f) for f in ((arm,) if A=='34' else ())]
L('Fehler im Dienst:',[x[-260:] for x in sh('logcat -d -s klar:E').splitlines()][:20]); end()
