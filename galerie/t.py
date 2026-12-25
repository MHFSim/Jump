from lib import *
import datetime as dt, tarfile, io, glob, statistics
init('app.klar.galerie'); api=int(A); DC='/sdcard/DCIM/'; now=dt.datetime.now()
P0='app.klar.galerie'; T0=time.time(); step0=step
NUR=('fotos','zoom','betrachter','auswahl','loeschen','sperren','abbruch','menge','zufall')
def step(f):
    if f.__name__ not in NUR: return
    weg(); L(f'[{time.time()-T0:.0f} s]'); step0(f)
    if f.__name__ not in ('start_ohne','teil','zufall') and not find('Einstellungen'): L('  Neustart',[n[0] for n in nodes()][:8]); shot('fehler_'+f.__name__,0); sh('am force-stop '+P0); start()
def shot(n,w=1.5):
    time.sleep(w); d=sp.run(['adb','exec-out','screencap','-j'],capture_output=True).stdout; j=d[:2]==b'\xff\xd8'
    if not j: d=sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout
    open(f'{O}/{n}.'+('jpg' if j else 'png'),'wb').write(d); L(n,'pid',sh('pidof '+P0).strip() or 'TOT')
def adb(*a,t=300): return sp.run(['adb',*a],capture_output=True,text=True,timeout=t)
def scan(): sh('content call --uri content://media --method scan_volume --arg external_primary',400)
def old(d,h=10,m=0): return (now-dt.timedelta(days=d)).replace(hour=h,minute=m,second=0)
def jpg(n,t): return open('b/'+n,'rb').read().replace(b'2001:01:01 01:01:01',t.strftime('%Y:%m:%d %H:%M:%S').encode())
def pack(name,files):
    with tarfile.open(name,'w') as z:
        for p,d,t in files: i=tarfile.TarInfo(p); i.size=len(d); i.mtime=int(t.timestamp()); i.mode=0o664; z.addfile(i,io.BytesIO(d))
def put(files):
    pack('/tmp/x.tar',files); adb('push','/tmp/x.tar','/data/local/tmp/x.tar'); L('  entpackt',sh('cd /sdcard && tar -xf /data/local/tmp/x.tar 2>&1 | tail -2; rm /data/local/tmp/x.tar',400).strip()); scan()
def q(what='_display_name:relative_path:is_favorite',where='',uri='images/media'): return sh(f'content query --uri content://media/external/{uri} --projection {what}'+(f' --where "{where}"' if where else ''))
def rows(where='',uri='images/media'): return q('_display_name:relative_path:datetaken:date_modified:is_favorite:_size',where,uri).strip()
def weg():
    sh('cmd statusbar collapse')
    for n,x,y in nodes():
        if n in ('Close app','Wait'): sh(f'input tap {x} {y}'); time.sleep(1); return
def tiles(): return [(n,x,y) for n,x,y in nodes() if re.match(r'(Foto|Video|Screenshot),',n)]
def allow(yes=True,w=2.5):
    time.sleep(1.5); r=[n for n in nodes() if n[0].lower() in (('allow','move to trash','delete','restore') if yes else ('deny','cancel',"don't allow",'don’t allow'))]
    if not r: L('  KEINE ABFRAGE',[n[0] for n in nodes()][:20]); return False
    sh(f'input tap {r[-1][1]} {r[-1][2]}'); L('  Systemabfrage:',r[-1][0]); time.sleep(w); return True
def alive(): L('  pid',sh('pidof app.klar.galerie').strip() or 'TOT', 'Meldung:',[n[0] for n in nodes() if re.search('verschoben|gesperrt|gelöscht|wiederher|kopiert|entsperrt|Favorit|nicht',n[0],re.I)][:4])
def sha(p): return sh(f'sha1sum "{p}"').split(' ')[0].strip()
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
# zwei Finger, eingespeist über ein kleines Hilfsprogramm
def pinch(cx,cy,a,b,ms=400): r=sh(f'CLASSPATH=/data/local/tmp/pinch.jar app_process /system/bin Pinch {cx} {cy} {a} {b} {ms} 2>&1').strip(); r=='ok' or L('  Zoom:',r[-200:]); time.sleep(1)
def frames(n):
    x=sh('dumpsys gfxinfo app.klar.galerie framestats'); v=[]; h=None
    for l in x.splitlines():
        if l.startswith('Flags,'): h=l.strip(',').split(',')
        elif h and re.match(r'^\d+,\d+,',l):
            r=dict(zip(h,map(int,l.strip(',').split(','))))
            if r['Flags']==0 or r['Flags']==4: v.append((r['SyncQueued']-r['HandleInputStart'])/1e6)
    v.sort(); L(f'  UI-Zeit {n}: {len(v)} Bilder, Median {statistics.median(v):.1f} ms, 90 % {v[int(len(v)*.9)]:.1f}, 99 % {v[int(len(v)*.99)]:.1f}, max {v[-1]:.1f}' if v else f'  UI-Zeit {n}: nichts')
def reset(): sh('dumpsys gfxinfo app.klar.galerie reset')

adb('root'); time.sleep(3); adb('wait-for-device'); sh('settings put system screen_off_timeout 1800000; svc power stayon true; settings put global hide_error_dialogs 1; settings put secure immersive_mode_confirmations confirmed; settings put secure stylus_handwriting_enabled 0; settings put secure show_ime_with_hard_keyboard 0'); L('sdk',api,'root',sh('id -u').strip(),sh('wm size').strip())
adb('push','b/pinch.jar','/data/local/tmp/pinch.jar')
F=[]
for n in range(18):
    for k in range(4): t=old([0,0,1,1,1,3,3,3,4,6,6,9,9,12,12,20,25,31][n]+k*[0,1,35,370][k],8+n%12,n*3%60); F.append((f'DCIM/{["Camera","Camera","Urlaub","Wien"][k]}/IMG_{n:02d}_{k}.jpg',jpg(f'IMG_{n:02d}.jpg',t),t))
for o in (3,5,6,8): t=old(0,7,o); F.append((f'Pictures/Drehung/DREH_{o}.jpg',jpg(f'DREH_{o}.jpg',t),t))
t=old(0,6); F.append(('Pictures/Drehung/GROSS.jpg',jpg('GROSS.jpg',t),t)); t=old(1,22); F.append(('Pictures/Screenshots/Screenshot_1.png',open('b/Screenshot_1.png','rb').read(),t)); t=old(0,12); F.append(('Download/KREIS.gif',open('b/KREIS.gif','rb').read(),t))
for n in (1,2): t=old(0,13,n); F.append((f'DCIM/Camera/VID_{n}.mp4',open(f'b/VID_{n}.mp4','rb').read(),t))
put(F); L('Medien',q('_id').count('Row:'),q('_id',uri='video/media').count('Row:'))
install('KlarGalerie.apk')

def start_ohne(): start(); shot('01_anfrage'); key(4); shot('02_ohne_zugriff'); texts()
step(start_ohne)
def teil():
    if api<34: return
    grant('READ_MEDIA_VISUAL_USER_SELECTED'); sh('am force-stop '+P0); start(); shot('03_teilzugriff'); texts(); tap('Mehr auswählen'); time.sleep(2); shot('04_mehr_auswaehlen'); L('  oben',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()[-90:]); key(4)
step(teil)
def fotos(): grant('READ_MEDIA_IMAGES','READ_MEDIA_VIDEO','ACCESS_MEDIA_LOCATION'); sh('am force-stop '+P0); start(w=4); shot('05_fotos'); texts(); sw(540,1800,540,700); shot('06_fotos_unten',.2); sw(540,700,540,1900); sw(540,700,540,1900)
step(fotos)
def zoom(): pinch(540,1200,120,420); shot('07_drei_spalten'); pinch(540,1200,420,120); pinch(540,1200,420,120); shot('08_fuenf_spalten'); pinch(540,1200,420,120); shot('09_monate'); pinch(540,1200,120,420); pinch(540,1200,120,420); shot('10_wieder_vier')
step(zoom)
def betrachter():
    r=tiles(); L('  Kacheln',len(r)); i=[n for n in r if n[0].startswith('Foto')][2]; sh(f'input tap {i[1]} {i[2]}'); shot('11_betrachter'); texts(); sw(900,1200,150,1200,250); shot('12_gewischt'); sw(900,1200,150,1200,250); sh('input tap 540 900; input tap 540 900'); shot('13_doppeltipp'); sw(700,1300,300,900,300); shot('14_verschoben'); sh('input tap 540 900; input tap 540 900'); time.sleep(1); tp(540,900); shot('15_mit_leiste'); tap('Infos'); shot('16_infos'); texts(); key(4); sh('input swipe 540 900 560 1500 700 & sleep 0.45; screencap -p /data/local/tmp/z.png'); adb('pull','/data/local/tmp/z.png',f'{O}/17_ziehen.png'); shot('18_geschlossen')
step(betrachter)
def suche(x,name): tap('Suchen'); time.sleep(.8); text(x); key(66); time.sleep(1); shot(name); L('  Treffer',[n[0] for n in nodes()][:6])
def gross():
    suche('gross','19_suche'); r=tiles(); tp(r[0][1],r[0][2],2.5); shot('20_gross'); pinch(540,1200,100,800); pinch(540,1200,150,800); time.sleep(1.5); shot('21_gross_zoom'); L('  ',sh('logcat -d -s klar | grep Ausschnitt | tail -3').strip()); key(4); time.sleep(1); key(4)
step(gross)
def drehung():
    suche('drehung','22_drehung'); r=tiles(); tp(r[0][1],r[0][2],2); shot('23_dreh_bild'); key(4); key(4); suche('gestern','24_gestern'); key(4); suche('screenshots','25_screenshots'); key(4)
step(drehung)
def gif(): suche('kreis','26_gif_suche'); r=tiles(); tp(r[0][1],r[0][2],2); shot('27_gif_a',.1); shot('28_gif_b',.4); ok('GIF bewegt sich',len({open(x,'rb').read() for x in glob.glob(O+'/2[78]_gif_*')})==2); key(4); key(4)
step(gif)
def video():
    suche('vid_1','29_video_suche'); r=tiles(); tp(r[0][1],r[0][2],2); shot('30_video'); tap('Abspielen',w=1.2); shot('31_video_laeuft',.1); tp(540,700,1); shot('32_video_leiste',.1); texts(); tap('Schleife',w=.3); tap('Ton',w=.3); time.sleep(6); shot('33_video_schleife'); L('  ',sh('logcat -d -s klar | grep Video').strip()); tap('Schleife',w=.3); tap('Ton',w=.3); key(4); key(4)
step(video)
def alben(): tap('Alben'); shot('34_alben'); texts(); tap('Wien, 18'); shot('35_album'); key(4); hold(300,700); shot('36_alben_auswahl'); key(4); tap('Favoriten'); shot('37_favoriten'); tap('Gesperrt'); shot('38_gesperrt_zu'); tap('Fotos')
step(alben)
def auswahl():
    r=[n for n in tiles() if n[0].startswith('Foto')]; a=r[0]; b=r[-3]; n0=len(r)
    # lang drücken und in einem Zug ziehen
    sh(f'input motionevent DOWN {a[1]} {a[2]}'); time.sleep(.8)
    for k in range(1,9): sh(f'input motionevent MOVE {a[1]+(b[1]-a[1])*k//8} {a[2]+(b[2]-a[2])*k//8}')
    sh(f'input motionevent UP {b[1]} {b[2]}'); shot('39_auswahl'); L('  ',[n[0] for n in nodes() if 'ausgewählt' in n[0]]); tap('Alle'); shot('40_alle'); L('  ',[n[0] for n in nodes() if 'ausgewählt' in n[0]]); tap('Alle'); sh('input swipe 540 700 540 1500 300'); time.sleep(1.5); r=tiles(); tp(400,r[0][2]-(r[1][1]-r[0][1])//2-60); shot('41_tag'); L('  Tag:',[n[0] for n in nodes() if 'ausgewählt' in n[0]]); tap('Auswahl beenden'); r=[n for n in tiles() if n[0].startswith('Foto') and n[2]>600]; a=r[0]; sh(f'input motionevent DOWN {a[1]} {a[2]}'); time.sleep(.8); sh('input motionevent MOVE 500 1500'); sh('input motionevent MOVE 540 1990'); time.sleep(3); sh('input motionevent UP 540 1990'); n=[n[0] for n in nodes() if 'ausgewählt' in n[0]]; ok('Ziehen am Rand scrollt weiter',bool(n) and int(n[0].split()[0])>30,n); shot('41b_ziehen_am_rand'); tap('Auswahl beenden'); tap('Fotos')
step(auswahl)
def favorit():
    suche('img_03_0','42_such_fav'); r=tiles(); tp(r[0][1],r[0][2],2); tap('Favorit'); shot('43_fav_abfrage'); allow(); shot('44_fav'); alive(); ok('Favorit gesetzt','is_favorite=1' in rows("_display_name='IMG_03_0.jpg'"),rows("_display_name='IMG_03_0.jpg'")); key(4); key(4); tap('Favoriten'); shot('45_favoriten'); tap('Fotos')
step(favorit)
def loeschen():
    suche('img_04_0','46_such'); r=tiles(); hold(r[0][1],r[0][2]); tap('Löschen'); allow(w=1); shot('47_geloescht',.2); tap('Rückgängig'); L('  zwischendurch im Papierkorb:',not rows("_display_name='IMG_04_0.jpg'").count('Row:')); allow(); alive(); ok('Rückgängig stellt her',rows("_display_name='IMG_04_0.jpg'").count('Row:')==1)
    r=tiles(); tp(r[0][1],r[0][2],2); tap('Löschen'); allow(); alive(); key(4); tap('Einstellungen'); shot('48_einstellungen'); tap('Papierkorb'); time.sleep(1); shot('49_papierkorb'); r=tiles(); hold(r[0][1],r[0][2]); shot('50_papierkorb_auswahl'); tap('Wiederherstellen'); allow(); alive(); ok('aus Papierkorb zurück',rows("_display_name='IMG_04_0.jpg'").count('Row:')==1); shot('51_papierkorb_leer'); key(4); key(4)
step(loeschen)
def endgueltig():
    suche('img_05_1','52_x'); r=tiles(); hold(r[0][1],r[0][2]); tap('Löschen'); allow(); key(4); tap('Einstellungen'); tap('Papierkorb'); time.sleep(1); r=tiles(); tp(r[0][1],r[0][2],2); shot('53_papierkorb_bild'); tap('Endgültig löschen'); allow(); alive(); ok('Datei weg',sh('ls -a /sdcard/DCIM/Camera | grep IMG_05_1').strip()==''); key(4); key(4)
step(endgueltig)
def verschieben():
    suche('img_06','54_x'); r=tiles(); p0=sha(DC+'Camera/IMG_06_0.jpg'); hold(r[0][1],r[0][2]); tap('Alle'); tap('Album'); shot('55_in_album'); tap('Neues Album'); text('Testalbum'); shot('56_neues_album'); tap('Speichern'); allow(w=1.5); shot('57_verschoben',.2); v0=sha(DC+'Testalbum/IMG_06_0.jpg'); tap('Rückgängig',w=3); L(rows("relative_path='DCIM/Testalbum/'")); ok('verschoben und unverändert',v0==p0)
    alive(); ok('zurückverschoben',sha(DC+'Camera/IMG_06_0.jpg')==p0 and sh('ls /sdcard/DCIM/Testalbum | wc -l').strip()=='0',sh('ls /sdcard/DCIM/Testalbum').strip()); r=tiles(); hold(r[0][1],r[0][2]); tap('Album'); tap('Kopieren'); tap('Wien'); time.sleep(3); alive(); L(rows("_display_name like 'IMG_06%'")); tap('Auswahl beenden') if find('Auswahl beenden') else 0; key(4)
step(verschieben)
def drehen():
    suche('img_07_0','58_x'); r=tiles(); tp(r[0][1],r[0][2],2); shot('59_vor_drehen'); tap('Mehr'); shot('60_mehr'); tap('Drehen'); allow(w=4); shot('61_gedreht'); L('  ',sh('logcat -d -s klar | grep -i dreh').strip()[-300:]); L(q('_display_name:orientation:datetaken',"_display_name='IMG_07_0.jpg'").strip()); key(4); key(4)
step(drehen)
vault='/data/data/app.klar.galerie/files/vault'
def sperren():
    f=DC+'Camera/IMG_08_0.jpg'; g=DC+'Camera/VID_2.mp4'; s=[sha(f),sha(g)]; L('  vorher',s,rows("_display_name='IMG_08_0.jpg'"))
    suche('img_08_0','62_x'); r=tiles(); hold(r[0][1],r[0][2]); tap('Sperren'); shot('63_keine_displaysperre'); key(4); L(sh('locksettings set-pin 1234').strip()); r=tiles(); tap('Sperren'); shot('64_hinweis'); texts(); r=[n for n in nodes() if n[0]=='Sperren']; sh(f'input tap {r[-1][1]} {r[-1][2]}'); time.sleep(3); shot('65_loeschabfrage')
    L('  private Kopie',sh(f'ls -la {vault}; sha1sum {vault}/*.bin').strip()); allow(False,4); alive(); ok('abgelehnt: Original da',sha(f)==s[0]); ok('abgelehnt: private Kopie weg',sh(f'ls {vault}/*.bin 2>/dev/null').strip()=='',sh(f'ls {vault}').split())
    r=tiles(); (hold(r[0][1],r[0][2]) if not find('Sperren') else 0); tap('Sperren',w=3); allow(w=4); alive(); ok('Original gelöscht',sh(f'ls {f} 2>/dev/null').strip()==''); ok('Prüfsumme der Kopie',s[0] in sh(f'sha1sum {vault}/*.bin')); key(4)
    suche('vid_2','66_x'); r=tiles(); hold(r[0][1],r[0][2]); tap('Sperren',w=3); allow(w=4); ok('Video gesperrt',s[1] in sh(f'sha1sum {vault}/*.bin')); key(4); L(sh(f'cat {vault}/index.json').strip()[:700])
    tap('Gesperrt'); tap('Entsperren',w=3); L('  ',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()[-90:]); time.sleep(2); text('1234'); key(66,4); shot('67_gesperrt_offen'); L('  secure',sh('dumpsys window windows | grep -A25 "app.klar.galerie/app.klar.galerie.Main" | grep -m1 -o SECURE').strip()); L('  Inhalt',[n[0] for n in tiles()]); r=tiles(); tp(r[0][1],r[0][2],2); L('  Betrachter',[n[0] for n in nodes()][:14]); key(4)
    key(3); start(w=2); shot('68_wieder_zu'); ok('nach Verlassen zu',not tiles() and find('Entsperren') is not None)
    # Verzeichnis beschädigen → Wiederaufbau
    sh('am force-stop '+P0); sh(f'echo kaputt > {vault}/index.json; ls -la {vault}'); start(); L('  ',sh('logcat -d -s klar | grep Verzeichnis | tail -1').strip()); tap('Gesperrt'); tap('Entsperren',w=2); time.sleep(2); text('1234'); key(66,4); r=tiles(); ok('Wiederaufbau',len(r)==2,r)
    hold(r[0][1],r[0][2]); tap('Alle'); tap('Entsperren',w=5); alive(); ok('Foto zurück, bitgleich',sha(f)==s[0]); ok('Video zurück, bitgleich',sha(g)==s[1]); L('  nachher',rows("_display_name='IMG_08_0.jpg'"),rows("_display_name='VID_2.mp4'",'video/media')); ok('Bereich leer',sh(f'ls {vault}/*.bin 2>/dev/null').strip()=='',sh(f'ls {vault}').split()); tap('Fotos')
step(sperren)
def oeffnen(): tap('Gesperrt'); tap('Entsperren',w=3); time.sleep(2); text('1234'); key(66,4)
def abbruch():
    f=DC+'Camera/IMG_09_0.jpg'; s=sha(f); suche('img_09_0','69_x'); r=tiles(); hold(r[0][1],r[0][2]); tap('Sperren',w=3); L('  Abfrage offen',sh(f'ls {vault}').split()); sh('am force-stop '+P0); start(w=4); ok('Abbruch: Original unverändert',sha(f)==s); ok('Abbruch: Kopie bleibt, solange die Abfrage noch bestätigt werden könnte',s in sh(f'sha1sum {vault}/*.bin'))
    # die übrig gebliebene Abfrage wird erst jetzt bestätigt → die Kopie ist das einzige Exemplar und muss da sein
    key(4,2); allow(); ok('Original weg',sh(f'ls {f} 2>/dev/null').strip()==''); start(w=3); oeffnen(); r=tiles(); ok('Kopie übernommen',len(r)==1,r); shot('69b_schwarz_wegen_schutz')
    tap('Einstellungen'); tap('Gesperrter Bereich'); shot('69c_bereich'); tap('Alle entsperren'); r=[n for n in nodes() if n[0]=='Entsperren']; L('  ',[n[0] for n in nodes()][-8:]); sh(f'input tap {r[-1][1]} {r[-1][2]}') if r else 0; time.sleep(5); ok('nach Abbruch zurück, bitgleich',sha(f)==s); key(4); key(4); tap('Fotos')
    # zweiter Abbruch, danach Neustart des Handys (nachgestellt über den Zähler)
    suche('img_10_0','69_y'); r=tiles(); hold(r[0][1],r[0][2]); tap('Sperren',w=3); f=DC+'Camera/IMG_10_0.jpg'; s=sha(f); sh('am force-stop '+P0); n=int(sh('settings get global boot_count').strip() or 0); sh(f'settings put global boot_count {n+1}'); start(w=4); key(4,2); allow(False); start(w=4); ok('nach Neustart aufgeräumt, Original da',sha(f)==s and sh(f'ls {vault}/*.bin 2>/dev/null').strip()=='',sh(f'ls {vault}').split())
step(abbruch)
def intents():
    i=re.search(r'_id=(\d+)',q('_id',"_display_name='IMG_11_0.jpg'")).group(1); sh('am force-stop '+P0); sh(f'am start -a android.intent.action.VIEW -d content://media/external/images/media/{i} -t image/jpeg -n {P0}/.Show'); shot('70_ansehen',3); sw(900,1200,150,1200,250); shot('71_ansehen_weiter'); key(4); L('  ',sh(f'am start -W -a android.intent.action.PICK -t image/* -n {P0}/.Choose | grep Time').split()); shot('72_auswaehlen',3); shot('72b_auswaehlen',3); L('  ',sh('logcat -d -v time -s klar | grep Seite | tail -3').strip()); key(4); sh(f'am start -a android.intent.action.GET_CONTENT -t image/* --ez android.intent.extra.ALLOW_MULTIPLE true -n {P0}/.Choose'); time.sleep(3); hold(300,900); shot('73_mehrere'); key(4); key(4); sh(f'am start -n {P0}/.Main --el show {i}'); shot('74_vom_widget',5); key(4)
step(intents)
def ausblenden(): tap('Alben'); hold(300,700); tap('Ausblenden',w=.5); shot('74b_ausgeblendet',.1); L('  Alben',[n[0] for n in nodes()][:7]); tap('Einstellungen'); tap('Ausgeblendete Alben'); shot('74c_ausgeblendete'); tap('Einblenden'); key(4); key(4); L('  Alben',[n[0] for n in nodes()][:7]); tap('Fotos')
step(ausblenden)
def widget():
    K='app.klar.kalender'; install('b/KlarKalender.apk'); sh(f'am start -n {K}/.Main --ez ask false'); time.sleep(4); key(4); sh(f'am start -n {K}/.Main'); time.sleep(3); tap('TimeTree'); tap('Andere Kalender-App wählen'); time.sleep(1);
    for _ in range(4):
        if any(n[0]=='Klar Galerie' for n in nodes()): break
        sw(540,1900,540,900,500)
    tap('Fotos',w=3); r=[n for n in nodes() if n[0] in ('Create','CREATE','Add','ALLOW','Allow')]; L('  Dialog',[n[0] for n in nodes()][:12]); sh(f'input tap {r[-1][1]} {r[-1][2]}') if r else 0; shot('77b_widget',5); texts(); tp(540,1100,5); shot('77c_widget_geoeffnet'); L('  oben',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()[-70:]); sh('am force-stop '+K); start()
step(widget)
def diashow(): tap('Alben'); tap('Wien, 1',False); tap('Mehr'); shot('75_album_mehr'); tap('Diashow',w=5.5); shot('76_diashow'); time.sleep(4); shot('77_diashow_weiter'); tp(540,900); key(4); key(4); tap('Fotos')
step(diashow)
def aussehen():
    tap('Einstellungen'); sw(540,2000,540,500); sw(540,2000,540,500); shot('78_einstellungen_unten'); tap('Dunkel',w=2); shot('79_dunkel_einst'); key(4); shot('80_fotos_dunkel'); tap('Alben'); shot('81_alben_dunkel'); tap('Fotos'); tap('Einstellungen'); sw(540,2000,540,500); sw(540,2000,540,500); tap('Automatisch'); key(4)
step(aussehen)
def quer(): sh('settings put system accelerometer_rotation 0; settings put system user_rotation 1'); time.sleep(2); shot('82_quer'); r=tiles(); tp(r[1][1],r[1][2],2); shot('83_quer_bild'); sh('settings put system user_rotation 0'); shot('84_hoch_bild',3); key(4); shot('85_hoch')
step(quer)
def menge():
    k=sorted(glob.glob('b/k/*.jpg')); d=[open(x,'rb').read() for x in k]; N=20000; t0=time.time(); pack('/tmp/y.tar',[(f'DCIM/Menge{i%5}/M_{i:05d}.jpg',d[i%len(d)],now-dt.timedelta(hours=1+i*1.1)) for i in range(N)]); adb('push','/tmp/y.tar','/data/local/tmp/y.tar'); sh('cd /data/media/0 && tar -xf /data/local/tmp/y.tar; chown -R media_rw:media_rw DCIM; rm /data/local/tmp/y.tar',400); scan(); L('  Medien',q('_id').count('Row:'),f'{time.time()-t0:.0f} s')
    sh('am force-stop '+P0); L(sh(f'am start -W -n {P0}/.Main | grep Time').strip()); time.sleep(8); L('  ',sh('logcat -d -s klar | grep Mediathek | tail -1').strip()[-60:]); shot('86_menge'); texts()
    a=tiles()[0][0]; sh('input swipe 540 1500 540 1300 40'); time.sleep(.15); b=tiles(); time.sleep(2); c=tiles(); L('  Schwung nach kurzem Wisch (200 px): vorher',a,'danach',c[0][0],len(c)); sh('input swipe 540 1700 540 900 60'); time.sleep(3); L('  Schwung nach kräftigem Wisch (800 px):',tiles()[0][0]); tap('Fotos',w=2); ok('zurück nach oben',find('Suchen') is not None)
    reset(); [sh('input swipe 540 1900 540 500 90') for _ in range(6)]; shot('87_menge_wischen',.3); frames('Wischen'); time.sleep(2); reset(); [sh('input swipe 540 1900 540 500 90') for _ in range(6)]; time.sleep(2.5); frames('Wischen, zweiter Durchgang'); reset(); [sh('input swipe 540 1900 540 700 700') for _ in range(4)]; frames('langsam'); time.sleep(1); shot('88_menge_ruhe')
    sw(540,1500,540,1200,200,w=.3); sh('input motionevent DOWN 1060 460'); 
    for y in range(500,1500,60): sh(f'input motionevent MOVE 1060 {y}')
    shot('89_schnellscroller',.4); sh('input motionevent UP 1060 1500'); shot('90_danach'); pinch(540,1200,420,120); pinch(540,1200,420,120); reset(); [sh('input swipe 540 1900 540 500 90') for _ in range(6)]; frames('Monate wischen'); shot('91_monate')
    pinch(540,1200,120,420); pinch(540,1200,120,420); sh('input swipe 540 700 540 1500 200'); time.sleep(1.5); r=tiles(); tp(r[3][1],r[3][2],2); reset(); [sw(900,1200,200,1200,130,w=.5) for _ in range(8)]; frames('Betrachter wischen'); shot('92_betrachter'); key(4); L('  Speicher',sh('dumpsys meminfo app.klar.galerie | grep -E "TOTAL PSS|Graphics:"').split('\n')); sh('input swipe 540 700 540 1700 300'); tap('Fotos'); time.sleep(1); suche('dezember m_00','93_suche_menge'); key(4)
step(menge)
sh('locksettings clear --old 1234')
def zufall():
    for n,s in ((1,7),(2,21),(3,99)): sh('am force-stop '+P0); start(w=2); monkey(n,s,1500); L('  pid',sh('pidof '+P0).strip() or 'TOT')
step(zufall)
L('Absturz:',sh('logcat -d -b crash | grep -c "app.klar.galerie"').strip()); end()
