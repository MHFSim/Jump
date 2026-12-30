from lib import *
import lib,ersatz as S,glob
P0='app.klar.dateien'; init(P0); X='/sdcard/'
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def shot(n,w=1.2):
    time.sleep(w); open(f'{O}/{n}.jpg','wb').write(sp.run(['adb','exec-out','screencap']+(['-j'] if int(A)>34 else ['-p']),capture_output=True).stdout); L(n,'pid',sh('pidof '+P0).strip() or 'TOT')
def ls(p): return sorted(sh(f"ls -A '{p}'").split('\n'))[1:]
def da(t,exact=False): return any((n[0]==t if exact else t in n[0]) for n in nodes())
def warte(f,s=20):
    t=time.time()
    while time.time()-t<s:
        try:
            if f(): return round(time.time()-t+.05,1)
        except Exception: pass
        time.sleep(.5)
def adb(*a): return sp.run(['adb',*a],capture_output=True,text=True,timeout=200)
_tap=lib.tap
def tap(t,exact=True,w=1.5):
    for k in range(3):
        p=_tap(t,exact,w)
        if p: return p
        q=_tap('Wait'); time.sleep(1.5)
def neustart(tab=None): sh('am force-stop '+P0); start(w=4); tab and tap(tab,w=1.5)
def halt(t,w=1): 
    p=find(t)
    if p: hold(*p,w)
    return p
def feld(n=0):
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml')
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if 'EditText' in a.get('class',''):
            if n==0: b=list(map(int,re.findall(r'\d+',a['bounds']))); return (b[0]+b[2])//2,(b[1]+b[3])//2
            n-=1
def schreib(s,n=0,leer=0):
    p=feld(n)
    if p: tp(*p,.6); key(123,.2); [key(67,.04) for _ in range(leer)]; text(s,.6)
    else: L('KEIN FELD')
sp.run(['adb','root']); time.sleep(4); sh('settings put system time_12_24 24; settings put secure show_ime_with_hard_keyboard 0; settings put secure stylus_handwriting_enabled 0'); sh('setprop persist.sys.timezone Europe/Vienna')
sh('wm density 480; settings put system font_scale 1.15; cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3); S.an()
sh(f"mkdir -p {X}Download {X}DCIM/Camera {X}Documents {X}Music {X}Movies '{X}Mein Ordner/Tief/Tiefer'")
for a,b in (('Bild 1.jpg','DCIM/Camera/'),('Bild 2.jpg','DCIM/Camera/'),('Bild 3.jpg','DCIM/Camera/'),('Bild 4.jpg','Download/'),('Bild 5.jpg','Download/'),('Bild 6.jpg','Mein Ordner/'),('Bild 1.jpg','Mein Ordner/Kopie von Bild.jpg'),('Bild 1.jpg','Download/Bild doppelt.jpg'),('Anleitung.pdf','Download/'),('Unterlagen.zip','Download/'),('Notiz.txt','Documents/'),('Lied.mp3','Music/'),('Video.mp4','Movies/'),('Notiz.txt','Mein Ordner/Tief/Tiefer/Versteck Notiz.txt'),('../KlarDateien.apk','Download/App.apk')): adb('push','b/'+a,X+b)
sh(f'dd if=/dev/urandom of={X}Download/Grosse\\ Datei.bin bs=1000000 count=70'); sh(f"touch '{X}Mein Ordner/.versteckt'"); sh('content call --uri content://media --method scan_volume --arg external_primary',200)
sp.run('sudo apt-get update >/dev/null 2>&1; sudo apt-get install -y samba >/tmp/apt.log 2>&1; sudo mkdir -p /srv/daten/Filme /srv/fest; sudo cp "b/Video.mp4" /srv/daten/Filme/; sudo cp "b/Bild 2.jpg" b/Lied.mp3 b/Anleitung.pdf /srv/daten/; sudo chmod -R 777 /srv/daten; sudo useradd -M testnutzer; printf "Geheim1\nGeheim1\n" | sudo smbpasswd -a -s testnutzer; printf "[global]\nnetbios name = WOHNZIMMER\nserver signing = mandatory\nserver min protocol = SMB2_02\n[Daten]\npath = /srv/daten\nwriteable = yes\ncreate mask = 0777\ndirectory mask = 0777\n[Nur Lesen]\npath = /srv/fest\n" | sudo tee /etc/samba/smb.conf; sudo systemctl unmask smbd; sudo systemctl restart smbd; sleep 2; sudo smbd -D; true',shell=True,capture_output=True)
def anfang():
    _tap('Wait'); time.sleep(2)
    install('KlarDateien.apk'); sh('logcat -c'); start(w=4); shot('01_ohne_zugriff'); texts(); tap('Erlauben',w=2); shot('02_android_frage'); L('oben',sh('dumpsys activity activities | grep -m1 topResumedActivity')[-90:]); key(4,1); sh(f'appops set {P0} MANAGE_EXTERNAL_STORAGE allow'); neustart(); shot('03_start',2); texts(); ok('Startseite','Handyspeicher' in str(nodes()))
def ordner():
    tap('Orte',w=2); shot('04_orte'); texts(); tap('Handyspeicher',w=2); shot('05_ordner'); texts(); tap('Mein Ordner'); shot('06_mein_ordner'); ok('versteckt nicht da',not da('.versteckt')); tap('Tief'); tap('Tiefer'); shot('07_pfad',.4); ok('Notiz da',da('Versteck Notiz.txt',True)); tap('Mein Ordner',w=1); ok('Pfad springt',da('Bild 6.jpg',True)); key(4,1); ok('zurück im Speicher',da('Download',True))
def dateien():
    tap('Mein Ordner'); tap('Menü'); tap('Neuer Ordner',w=1.5); schreib('Neu hier'); shot('10_neuer_ordner',.2); tap('Speichern',w=2); ok('Ordner angelegt','Neu hier' in ls(X+'Mein Ordner'))
    halt('Bild 6.jpg'); shot('11_auswahl',.6); tap('Kopieren'); shot('12_einfuegen',.5); tap('Neu hier'); tap('Hier einfügen',w=3); shot('13_eingefuegt',.2); ok('kopiert',ls(X+'Mein Ordner/Neu hier')==['Bild 6.jpg'],ls(X+'Mein Ordner/Neu hier')); ok('gleich',sh(f"cd '{X}Mein Ordner'; md5sum 'Bild 6.jpg' 'Neu hier/Bild 6.jpg' | cut -c1-32 | uniq | wc -l").strip()=='1')
    key(4,1); halt('Bild 6.jpg'); tap('Verschieben'); tap('Neu hier'); tap('Hier einfügen',w=2); shot('14_gibt_es',.3); tap('Beide behalten',w=3); ok('beide',ls(X+'Mein Ordner/Neu hier')==['Bild 6 (2).jpg','Bild 6.jpg'],ls(X+'Mein Ordner/Neu hier')); ok('Quelle weg','Bild 6.jpg' not in ls(X+'Mein Ordner'))
    halt('Bild 6.jpg'); tap('Mehr'); shot('15_mehr',.4); tap('Umbenennen',w=1.5); shot('16_umbenennen',.4); text('Neuer Name'); tap('Speichern',w=2); ok('umbenannt','Neuer Name.jpg' in ls(X+'Mein Ordner/Neu hier'),ls(X+'Mein Ordner/Neu hier'))
    halt('Neuer Name.jpg'); tap('Löschen',w=1.5); shot('17_geloescht',.1); ok('gelöscht','Neuer Name.jpg' not in ls(X+'Mein Ordner/Neu hier')); tap('Rückgängig',w=2); ok('rückgängig','Neuer Name.jpg' in ls(X+'Mein Ordner/Neu hier')); halt('Neuer Name.jpg'); tap('Löschen',w=2); key(4,1)
    halt('Neu hier'); tap('Mehr'); tap('Details',w=1.5); shot('18_details',.5); key(4,1); tap('Mehr'); tap('Als ZIP packen',w=1.5); tap('Speichern',w=3); ok('gepackt','Neu hier.zip' in ls(X+'Mein Ordner')); halt('Neu hier.zip'); tap('Mehr'); tap('Entpacken',w=3); shot('19_entpackt',.2); ok('entpackt','Neu hier (2)' in ls(X+'Mein Ordner'),ls(X+'Mein Ordner'))
    ok('keine Reste',not [x for x in sh(f'find {X} -name ".klar-*"').split('\n') if x]); tap('Menü'); tap('Ansicht'); shot('20_ansicht',.5); tap('Kacheln',w=2); shot('21_kacheln'); tap('Menü'); tap('Ansicht'); tap('Liste',w=1.5)
def korb():
    neustart('Papierkorb'); shot('22_papierkorb'); texts(); ok('drin',da('Neuer Name.jpg',True)); halt('Neuer Name.jpg'); shot('23_korb_auswahl',.5); tap('Wiederherstellen',w=2.5); ok('zurück','Neuer Name.jpg' in ls(X+'Mein Ordner/Neu hier')); ok('leer',da('Der Papierkorb ist leer')); shot('24_korb_leer',.3)
def vorschau():
    neustart(); tap('Bilder',w=2.5); shot('30_bilder'); tap('Bild 3.jpg',w=1.5); shot('31_bild',.4); sw(900,1200,200,1200,150); shot('32_naechstes',.6); w=540; sh(f'input tap {w} 1200 & input tap {w} 1200; wait'); shot('33_zoom',.8); key(4,1.5); ok('wieder in Bilder',da('Bild 3.jpg',True)); key(4,1)
    tap('Videos',w=2); tap('Video.mp4',w=3); shot('34_video',.2); tp(540,700,1.5); shot('35_video_blank',.1); key(4,1); key(4,1); tap('Musik',w=2); tap('Lied.mp3',w=2.5); shot('36_musik',.3); ok('spielt','state:started' in sh('dumpsys audio | grep -A40 "players:"') or 'state=started' in sh('dumpsys audio')); key(4,1); key(4,1); tap('Dokumente',w=2); shot('37_dokumente',.2); tap('Anleitung.pdf',w=3); shot('38_pdf',.3); sw(540,1800,540,500,200); sh('input tap 540 1200 & input tap 540 1200; wait'); shot('39_pdf_zoom',1); key(4,1); tap('Notiz.txt',w=2); shot('40_text',.3); key(4,1); key(4,1); tap('Downloads',w=2); tap('Unterlagen.zip',w=2); shot('41_im_archiv',.3); texts(); ok('Ausbruch entschärft',da('raus.txt',True)); tap('Foto.jpg',w=2.5); shot('42_bild_im_archiv',.3); key(4,1); key(4,1); halt('Unterlagen.zip'); tap('Mehr'); tap('Entpacken',w=3); ok('Umlaute','Übung ä.txt' in ls(X+'Download/Unterlagen/Notizen'),ls(X+'Download/Unterlagen'))
def speicher():
    neustart(); tap('Speicher-Übersicht',w=2); shot('50_speicher'); tap('Große Dateien',w=2.5); shot('51_gross'); ok('große Datei',da('Grosse Datei.bin',True)); key(4,1); tap('Doppelte Dateien',w=4); shot('52_doppelt'); ok('doppelt',da('Bild doppelt.jpg',True)); tap('Kopien auswählen',w=1); shot('53_kopien',.4); key(4,1); key(4,1); tap('Größte Ordner',w=3); shot('54_ordner'); tap('Download',w=2); shot('55_tiefer',.2); key(4,1); key(4,1); key(4,1); tap('Suchen',w=1.5); text('notiz',2); shot('56_suche'); ok('gefunden',da('Versteck Notiz.txt',True) and da('Notiz.txt',True))
def sperren():
    neustart('Gesperrt'); shot('60_gesperrt'); tap('Entsperren',w=1.5); shot('61_ohne_pin',.3); key(4,1); sh('locksettings set-pin 1234'); time.sleep(1); tap('Start'); tap('Downloads',w=2); halt('Bild 5.jpg'); tap('Mehr'); tap('Sperren',w=1.5); shot('62_hinweis',.4); tap('Sperren',w=3); ok('gesperrt','Bild 5.jpg' not in ls(X+'Download') and 'Bild 5.jpg' in ls(f'/data/data/{P0}/files/tresor'),ls(f'/data/data/{P0}/files/tresor')); key(4,1); tap('Gesperrt'); tap('Entsperren',w=2.5); text('1234'); key(66,3); texts(); ok('offen',da('Bild 5.jpg',True)); key(3,2); start(w=2); ok('wieder zu',not da('Bild 5.jpg',True) and da('Entsperren',True)); shot('63_wieder_zu',.3)
    tap('Entsperren',w=2.5); text('1234'); key(66,3); halt('Bild 5.jpg'); tap('Verschieben',w=1); tap('Orte',w=1.5); tap('Handyspeicher',w=1.5); tap('Download',w=1.5); tap('Hier einfügen',w=3); ok('entsperrt zurück','Bild 5.jpg' in ls(X+'Download') and not ls(f'/data/data/{P0}/files/tresor')); L('Mediathek',sh("content query --uri content://media/external/images/media --projection _display_name:_size:relative_path"))
    sh('locksettings clear --old 1234')
def karte():
    sh('sm set-virtual-disk true'); time.sleep(5); d=sh('sm list-disks').strip().split('\n')[0]; sh(f'sm partition {d} public'); time.sleep(8); L('Karte',sh('sm list-volumes'),sh('ls /storage')); neustart('Orte'); time.sleep(2); shot('70_karte'); texts(); n=[x[0] for x in nodes() if 'SD' in x[0] or 'sd' in x[0].lower() and 'karte' in x[0].lower() or 'Virtual' in x[0]]; L(n)
    if n: tap(n[0],w=2); shot('71_karte_leer',.2); key(4,1); tap('Handyspeicher',w=1.5); tap('Download',w=1.5); halt('Grosse Datei.bin'); tap('Kopieren'); key(4,1); key(4,1); tap(n[0],w=1.5); tap('Hier einfügen',w=.4); shot('72_fortschritt',0); time.sleep(12); sw(540,1900,540,300,300); time.sleep(1); shot('73_auf_karte'); u=[x for x in sh('ls /storage').split() if '-' in x][0]; ok('auf Karte gleich',sh(f"md5sum /storage/{u}/Grosse*.bin {X}Download/Grosse*.bin | cut -c1-32 | uniq | wc -l").strip()=='1',ls(f'/storage/{u}')); halt('Grosse Datei.bin'); tap('Löschen',w=2); ok('Papierkorb auf Karte','.KlarPapierkorb' in ls(f'/storage/{u}'),ls(f'/storage/{u}'))
    sh('sm set-virtual-disk false'); time.sleep(4); shot('74_karte_weg'); ok('Karte weg, App lebt',bool(sh('pidof '+P0).strip()))
def pin(): text('1234'); key(66,3)
def server():
    O2='/tmp/orte/'; S.orte(); sh(f'pm grant {P0} android.permission.POST_NOTIFICATIONS'); sh('locksettings set-pin 1234'); os.makedirs(S.R+'/Alter Ordner',exist_ok=True); open(S.R+'/alt.txt','w').write('alt')
    neustart('Orte'); tap('Server-PC',w=1.5); schreib('abcd-2345'); tap('Verbinden',w=3); shot('80_nachfrage',.3); L('oben',sh('dumpsys activity activities | grep -m1 topResumedActivity')[-90:]); ok('fragt nach PIN',not da('Alter Ordner')); pin(); shot('81_alter_server',.3); ok('alter Server geht noch',da('Alter Ordner',True)); halt('Alter Ordner'); tap('Mehr'); tap('Anheften',w=1.5); halt('alt.txt'); tap('Löschen',w=2.5)
    S.V=2; neustart('Orte'); shot('82_orte',1); ok('angeheftet umgezogen',da('Alter Ordner',True) and da('Ablage')); tap('Server-PC',w=2); pin(); shot('83_server_orte',.3); texts(); ok('alle Orte',da('Desktop',True) and da('Mein Stick (E)',True) and da('Ablage',True)); halt('Desktop'); ok('Orte nicht auswählbar',not da('ausgewählt'))
    tap('Ablage',w=2); ok('Ablage',da('Alter Ordner',True)); key(4,1.5); key(4,1.5); tap('Papierkorb',w=3); shot('84_korb',.2); ok('alter Papierkorb da',da('alt.txt',True)); halt('alt.txt'); tap('Wiederherstellen',w=3); ok('altes wiederhergestellt',os.path.exists(S.R+'/alt.txt'),os.listdir(S.R))
    tap('Orte',w=1.5); tap('Handyspeicher',w=1.5); tap('Download',w=1.5); halt('Bild 4.jpg'); [tap(x,w=.4) for x in ('Anleitung.pdf','Grosse Datei.bin')]; tap('Kopieren'); key(4,1); key(4,1); tap('Server-PC',w=2); shot('85_ziel_oben',.2); tap('Mein Stick (E)',w=2); tap('Hier einfügen',w=.3); shot('86_hochladen',0); ok('auf USB',warte(lambda: sorted(x for x in os.listdir(O2+'Mein Stick (E)') if x[0]!='.')==['Anleitung.pdf','Bild 4.jpg','Grosse Datei.bin'],60),os.listdir(O2+'Mein Stick (E)')); time.sleep(2); shot('87_stick',.5)
    ok('gleich',sp.run(['cmp','b/Bild 4.jpg',O2+'Mein Stick (E)/Bild 4.jpg']).returncode==0); halt('Bild 4.jpg'); tap('Verschieben'); key(4,1.5); tap('Desktop',w=2); tap('Hier einfügen',w=4); ok('USB nach Desktop verschoben',os.listdir(O2+'Desktop')==['Bild 4.jpg'] and not os.path.exists(O2+'Mein Stick (E)/Bild 4.jpg'),os.listdir(O2+'Desktop')); n=len(S.LOG); halt('Bild 4.jpg'); tap('Verschieben'); key(4,1.5); tap('Bilder',w=2); tap('Hier einfügen',w=3); ok('Desktop nach Bilder ohne Umweg',os.path.exists(O2+'Bilder/Bild 4.jpg') and not any(x[0]=='get' for x in S.LOG[n:]) or [x for x in S.LOG[n:]][-6:])
    halt('Bild 4.jpg'); tap('Löschen',w=2.5); ok('Papierkorb des Ortes',glob.glob(O2+'Bilder/.KlarPapierkorb/*/Bild 4.jpg')); tap('Rückgängig',w=2.5); ok('zurück',os.path.exists(O2+'Bilder/Bild 4.jpg')); halt('Bild 4.jpg'); tap('Löschen',w=2.5); tap('Menü'); tap('Papierkorb',w=2); shot('88_korb_ort',.2); ok('im Papierkorb',da('Bild 4.jpg',True)); key(4,1)
    tap('Menü'); tap('Neuer Ordner',w=1.5); schreib('Neu'); tap('Speichern',w=2); ok('Ordner am Server',os.path.isdir(O2+'Bilder/Neu')); key(4,1.5); tap('Mein Stick (E)',w=2); S.USB=False; key(4,2); shot('89_stick_weg',.5); ok('Stick verschwindet',not da('Mein Stick (E)',True)); S.USB=True
    tap('Desktop',w=1.5); key(3,2); start(w=2); ok('kurz weg: noch offen',not da('Entsperren') and da('Desktop')); key(3,1); time.sleep(125); start(w=3); shot('89a_nach_2_min',.2); texts(); ok('nach 2 Minuten zu',not da('Dieser Ordner ist leer') and da('Handyspeicher',True)); tap('Papierkorb',w=2.5); ok('Papierkorb ohne Server',not da('Bild 4.jpg',True)); sh('locksettings clear --old 1234')
def pc():
    L('samba',sp.run('systemctl is-active smbd; tail -2 /tmp/apt.log; ss -ltn | grep 445',shell=True,capture_output=True,text=True).stdout); neustart('Orte'); tap('PC im WLAN hinzufügen',w=2); shot('90_suche_pc',.2); time.sleep(8); shot('91_gefunden',.2); texts(); tap('Adresse eingeben',w=1.5); schreib('10.0.2.2'); tap('Speichern',w=1.5); schreib('testnutzer',0); schreib('falsch',1); tap('Verbinden',w=4); shot('92_falsch',.2); ok('falsches Passwort',da('Benutzername oder Passwort stimmt nicht')); schreib('Geheim1',1,8); tap('Verbinden',w=4); shot('93_freigaben',.3); texts(); ok('Freigaben',da('Daten',True)); tap('Daten',w=2.5); shot('94_daten',1.5); tap('Lied.mp3',w=4); shot('95_musik_vom_pc',.2); ok('spielt vom PC','state:started' in sh('dumpsys audio')); key(4,1); tap('Filme',w=2); tap('Video.mp4',w=4); shot('96_video_vom_pc',.2); key(4,1); halt('Video.mp4'); tap('Kopieren'); [key(4,1.2) for _ in range(3)]; tap('Handyspeicher',w=1.5); tap('Mein Ordner',w=1.5); tap('Hier einfügen',w=4); ok('vom PC geholt','Video.mp4' in ls(X+'Mein Ordner'),ls(X+'Mein Ordner')); ok('gleich',sh(f"md5sum '{X}Mein Ordner/Video.mp4' {X}Movies/Video.mp4 | cut -c1-32 | uniq | wc -l").strip()=='1')
    key(4,1); key(4,1); shot('97_orte_alles',1)
def teilen():
    d=re.findall(r'_id=(\d+)',sh('content query --uri content://media/external/images/media --projection _id')); sh('am force-stop '+P0); sh(f"am start -a android.intent.action.SEND -t image/jpeg --grant-read-uri-permission --eu android.intent.extra.STREAM content://media/external/images/media/{d[-1]} -n {P0}/.Main"); time.sleep(3); shot('98_speichern_aus',.3); tap('Handyspeicher',w=1.5); tap('Documents',w=1.5); tap('Hier speichern',w=3); shot('99_gespeichert',.1); ok('gespeichert',len(ls(X+'Documents'))>=2,ls(X+'Documents'))
    neustart(); tap('Einstellungen',w=1.5); shot('99a_einstellungen'); key(4,1); sh('settings put system font_scale 1.0; wm density 420'); time.sleep(2); neustart(); shot('99b_normal',2)
def halb(n,von=1700,bis=1450,x=540):
    """Bild mitten im Scrollen, Finger noch unten"""
    sh(f'input motionevent DOWN {x} {von}; input motionevent MOVE {x} {von-60}; input motionevent MOVE {x} {(von+bis)//2}; input motionevent MOVE {x} {bis}; sleep 0.4'); shot(n,0); sh(f'input motionevent UP {x} {bis}'); time.sleep(.8)
def linien():
    for k in range(40): sh(f"mkdir '{X}Mein Ordner/Fach {k:02d}'; echo x > '{X}Mein Ordner/Text {k:02d}.txt'")
    neustart(); halb('l1_start'); halb('l2_start',1700,1500); sw(540,1700,540,900,150); shot('l3_start_ende')
    neustart('Orte'); halb('l4_orte',1500,1300); neustart('Orte'); tap('Handyspeicher',w=2); halb('l5_ordner'); halb('l6_ordner',1700,1480); tap('Mein Ordner',w=2) or L('?'); halb('l7_viele'); sw(540,1700,540,700,120); shot('l8_wurf',.1); shot('l9_ruhe',1.5)
    sw(540,900,540,1900,80); sw(540,900,540,1900,80); sw(540,900,540,1900,80); shot('l10_oben',.05)
    neustart(); tap('Einstellungen',w=1.5); halb('l11_einst')
def datum():
    sh(f"touch -d '2025-05-03 10:00:00' '{X}Mein Ordner/Bild 6.jpg' '{X}Download/Anleitung.pdf'; mkdir -p '{X}Mein Ordner/A_b%c'; echo x > '{X}Mein Ordner/A_b%c/in.txt'; touch -d '2024-01-02 08:00:00' '{X}Mein Ordner/A_b%c/in.txt'"); sh('content call --uri content://media --method scan_volume --arg external_primary',200)
    neustart(); shot('d1_start'); sw(540,1700,540,900,200); shot('d2_zuletzt'); texts(); neustart('Orte'); tap('Handyspeicher',w=2); shot('d3_ordner'); texts(); tap('Mein Ordner',w=2); shot('d4_mein'); texts(); ok('Bearbeitet',da('Bearbeitet: 3. Mai'))
    tap('Menü'); tap('Ansicht'); shot('d5_ansicht',.6); tap('Hinzugefügt',w=2.5); shot('d6_hinzu'); texts(); ok('Hinzugefügt',da('Hinzugefügt: Heute')); tap('A_b%c',w=2); shot('d7_sonder'); ok('Sonderzeichen',da('Hinzugefügt: Heute')); key(4,1.5)
    halt('Bild 6.jpg') or sw(540,1700,540,1100,300); halt('Bild 6.jpg'); tap('Mehr'); tap('Details',w=2); shot('d8_details',.5); texts(); key(4,1); key(4,1)
    tap('Menü'); tap('Ansicht'); tap('Datum',w=2); shot('d9_sortiert'); tap('Menü'); tap('Ansicht'); tap('Kacheln',w=2); shot('d10_kacheln'); tap('Menü'); tap('Ansicht'); tap('Liste',w=1.5)
    neustart(); tap('Suchen',w=2); text('Text 0',2); shot('d11_suche'); texts(); neustart(); tap('Einstellungen',w=1.5); shot('d12_einst'); tap('Bearbeitet',w=1); neustart('Orte'); tap('Handyspeicher',w=2); shot('d13_wieder'); ok('wieder Bearbeitet',da('Bearbeitet:'))
def ruhe():
    neustart('Orte'); neustart(); time.sleep(4); sh(f'dumpsys gfxinfo {P0} reset'); time.sleep(5); L('Bilder in Ruhe',sh(f'dumpsys gfxinfo {P0} | grep "Total frames"').strip())
def srv():
    S.orte(); S.V=2; sh('locksettings set-pin 1234'); open('/tmp/orte/Desktop/Plan.txt','w').write('x'); neustart('Orte'); tap('Server-PC',w=1.5); schreib('abcd-2345'); tap('Verbinden',w=3); pin(); shot('s1_orte',1); texts(); tap('Desktop',w=2); shot('s2_desktop'); texts(); ok('Server bearbeitet',da('Bearbeitet: Heute')); tap('Menü'); tap('Ansicht'); tap('Hinzugefügt',w=3); shot('s3_hinzu'); texts(); ok('Server hinzugefügt',da('Hinzugefügt: 25. Dez')); sh('locksettings clear --old 1234')
NUR='anfang linien datum srv ruhe'.split()
for f in (anfang,linien,datum,srv,ruhe,ordner,dateien,korb,vorschau,speicher,sperren,karte,server,pc,teilen):
    if not NUR or f.__name__ in NUR: step(f)
init(P0); start(w=2); monkey(1,5,2500); L('Absturz:',sh('logcat -d -b crash | grep -c "app.klar.dateien"').strip()); end()
