from lib import *
import lib,json,urllib.request,ersatz as S
z=S.z; it=S.it; E='app.klar.einkauf'; K='app.klar.kalender'; X={}
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def da(x): return any(x in n[0] for n in nodes())
def warte(f,s=20):
    t=time.time()
    while time.time()-t<s:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.5)
    return False
def call(n,b,t=None):
    r=urllib.request.Request('http://127.0.0.1:4555/api/'+n,json.dumps(b).encode(),{'authorization':'Bearer '+t} if t else {})
    return json.loads(urllib.request.urlopen(r,timeout=10).read())
def anna(k,**d): return call('einkauf/sync',{'since':0,'now':S.now(),'push':[{'k':k,'m':S.now(),'d':d}]},X['anna'])
def d(k): return it.get(k,{}).get('d',{})
def feld(n):
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml')
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if 'EditText' in a.get('class',''):
            if n==0: b=list(map(int,re.findall(r'\d+',a['bounds']))); return (b[0]+b[2])//2,(b[1]+b[3])//2
            n-=1
def such(s):
    p=feld(0)
    if p: tp(*p,1); text(s,1.5)
    else: L('KEIN FELD')
def zu():
    if 'mInputShown=true' in sh('dumpsys input_method | grep mInputShown'): key(4,1)
def auf(p,w=4): sh(f'am start -n {p}/.Main'); time.sleep(w)
sp.run(['adb','root']); time.sleep(5); sh('settings put secure stylus_handwriting_enabled 0; settings put secure show_ime_with_hard_keyboard 1; settings put system time_12_24 24')
sh('wm density 480'); sh('cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3); S.an(); init(E); key(3,2)
def anmeldung():
    install('KlarEinkauf.apk'); sh('logcat -c'); auf(E,8); auf(E); shot('01_ohne_kalender',.5); texts(); ok('ohne Kalender: Umzugscode',da('Umzugscode'))
    install('../kalender/KlarKalender.apk','-g'); sh(f'am force-stop {E}'); auf(E); shot('02_alter_kalender',.3); ok('fremder/alter Kalender',da('aktualisieren')); sh(f'pm uninstall {K}')
    install('KlarKalender.apk','-g'); sh(f'am force-stop {E}'); auf(E); shot('03_nicht_angemeldet',.3); ok('Kalender nicht angemeldet',da('Bitte zuerst im Klar Kalender anmelden')); tap('Klar Kalender öffnen',w=7)
    p=feld(0); tp(*p,1); text('Max'); p=feld(1); tp(*p,1); text('1357'); zu(); tap('Los geht’s',w=6); shot('04_kalender',.3); ok('Kalender angemeldet',len(z.m)==1)
    X['anna']=call('join',{'name':'Anna','code':'1357'})['token']; auf(E,6); shot('05_leer',.3); texts(); ok('automatisch angemeldet',da('Die Liste ist leer')); ok('Mitglieder',da('Mitglieder: Max, Anna'))
def hinzu():
    such('2 l mil'); shot('10_suche',.3); texts(); tap('Milch',False,w=2.5); ok('Milch mit Menge',d('k:milch').get('q')=='2 l' and d('k:milch').get('o'),d('k:milch')); shot('11_milch',.2)
    text('brotchen',1.5); shot('12_synonym',.2); ok('Suchwort findet Semmeln',da('Semmeln')); key(66,2.5); ok('Eingabetaste nimmt Semmeln',d('k:semmeln').get('o'),list(it))
    text('grillzange',1.5); shot('13_eigener',.2); texts(); key(66,2.5); ok('eigener Artikel',d('e:grillzange').get('n')=='Grillzange' and d('e:grillzange').get('o'),d('e:grillzange'))
    text('Kaffee ganze Bohnen',1); key(66,2.5); ok('Zusatz erkannt',d('k:kaffee').get('q')=='ganze Bohnen',d('k:kaffee')); zu(); shot('14_liste',.8); texts()
def live():
    for k,n,c,q in [('tomaten','Tomaten','ob','500 g'),('bananen','Bananen','ob','6 Stück'),('eier','Eier','mi','10er'),('topfen','Topfen','mi',''),('faschiertes','Faschiertes','fl','500 g'),('klopapier','Klopapier','ha',''),('geschirrspuelsalz','Geschirrspülsalz','ha',''),('butter','Butter','mi','')]: anna('k:'+k,n=n,c=c,i=k,q=q,o=True)
    ok('erscheint live',warte(lambda: da('Tomaten') and da('Klopapier'),12)); shot('20_voll',.8); texts()
def abhaken():
    tap('Milch, 2 l',False,w=.6); shot('21_entfernt',.1); ok('in Planen entfernt',warte(lambda: d('k:milch')['o'] is False,8)); ok('Zuletzt verwendet',da('Zuletzt verwendet')); tap('Butter',False,w=.8); tap('Rückgängig',w=2.5); ok('Rückgängig',d('k:butter')['o'] is True)
def einkaufen():
    tap('Einkaufen',w=3); shot('24_einkaufen',.4); texts(); ok('Fortschritt',da('0 von')); ok('noch offen',da('Noch offen') and not da('Im Wagen'))
    for x in ('Tomaten','Butter','Eier'): tap(x,False,w=1.2)
    shot('25_drei_im_wagen',.6); texts(); y=(find('Kaffee',False) or (0,0))[1]; ok('Offenes unten',y>1500 and y>(find('Tomaten',False) or (0,9999))[1],y); ok('im Wagen am Server',warte(lambda: d('k:tomaten')['w'] and d('k:butter')['w'] and d('k:eier')['w'] and d('k:butter')['o'],8)); ok('drei im Wagen',da('3 von') and da('Tomaten, 500 g, im Wagen'))
    tap('Eier',False,w=1.5); ok('zurücklegen',warte(lambda: d('k:eier')['w'] is False,8)); anna('k:semmeln',w=True); time.sleep(3); ok('Anna legt etwas in den Wagen',da('Semmeln, im Wagen'))
    tap('Planen',w=2); shot('26_planen_mit_wagen',.4); ok('Planen zeigt Wagen',da('Tomaten, 500 g, im Wagen')); tap('Einkaufen',w=2)
    shot('27_unten',.3); tap('Liste löschen',w=1.5); shot('28_loeschen',.3); texts(); tap('Nur was im Wagen ist',w=2); shot('29_nur_wagen',.3); ok('nur Wagen gelöscht',warte(lambda: not d('k:tomaten')['o'] and d('k:kaffee')['o'],8)); tap('Rückgängig',w=2.5); ok('Rückgängig stellt Wagen wieder her',warte(lambda: d('k:tomaten')['o'] and d('k:tomaten')['w'],8)); anna('k:tomaten',o=False); time.sleep(2); tap('Planen',w=2)
def ende():
    auf(E,2); tap('Einkaufen',w=2)
    L_=[('apfel','Äpfel','ob'),('birnen','Birnen','ob'),('gurke','Gurke','ob'),('salat','Salat','ob'),('brokkoli','Brokkoli','ob'),('toast','Toastbrot','br'),('kaese','Käse','mi'),('obers','Schlagobers','mi'),('speck','Speck','fl'),('reis','Reis','vo'),('nudeln','Nudeln','vo'),('mehl','Mehl','ge'),('salz','Salz','ge'),('pizza','Tiefkühlpizza','ti'),('chips','Chips','sn'),('wasser','Mineralwasser','tr'),('cola','Cola','tr'),('seife','Seife','pf'),('shampoo','Shampoo','pf'),('zahnpasta','Zahnpasta','pf')]
    for k,n,c in L_: anna('k:'+k,n=n,c=c,i=k,o=True)
    time.sleep(3); shot('76a_lang',.4); ok('lange Liste unten',da('Shampoo')); tap('Shampoo',False,w=.35); shot('76b_lang_getippt',.1); time.sleep(1); shot('76c_lang',.3); ok('bleibt unten',da('Zahnpasta')); sw(540,700,540,1700,300,w=1); sw(540,700,540,1700,300,w=1); shot('76d_lang_oben',.3)
    for k in [k for k,o in it.items() if o['d']['o']]: anna(k,w=True)
    time.sleep(3); shot('77_alles_im_wagen',.4); texts(); ok('alles im Wagen',da('Alles im Wagen')); tap('Liste löschen',w=1.5); shot('78_bestaetigen',.3); tap('Löschen',w=1); shot('79_leer',.1); tap('Rückgängig',w=3); ok('Liste wieder da',warte(lambda: d('k:kaffee')['o'],8)); tap('Liste löschen',w=1.5); tap('Löschen',w=2.5); ok('ganze Liste gelöscht',warte(lambda: not any(o['d']['o'] for o in it.values()),8) and da('Die Liste ist leer')); anna('k:kaffee',o=True); tap('Planen',w=2)
def blatt():
    p=find('Kaffee',False); hold(*p,2); shot('30_blatt',.3); texts(); ok('wer und wann',da('Von Max, heute')); y=find('250 g',False) or find('1 kg',False) or (540,1530); sw(900,y[1],300,y[1],300); tap('500 g',w=1); shot('31_menge',.2); tap('Fertig',w=2.5); ok('Menge ergänzt',d('k:kaffee')['q']=='500 g, ganze Bohnen',d('k:kaffee')['q'])
    p=find('Grillzange',False); hold(*p,2); shot('32_eigener',.3); tap('Kategorie',w=1.5); shot('33_kategorie',.3); tap('Haushalt',w=2.5); ok('Kategorie geändert',d('e:grillzange')['c']=='ha')
def foto():
    sp.run(['adb','push','foto.jpg','/sdcard/Pictures/foto.jpg']); sh('am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/foto.jpg'); time.sleep(3)
    p=find('Kaffee',False); hold(*p,2); tap('Foto aus der Galerie',w=6); shot('40_auswahl',.3); texts()
    q=next(((x,y) for n,x,y in nodes() if 'Photo taken' in n or 'Foto' in n and 'aufgenommen' in n),None) or (180,900); tp(*q,4)
    for t in ('Add','Done','Hinzufügen','Fertig'):
        if 'einkauf' not in sh('dumpsys activity activities | grep -m1 topResumedActivity'): tap(t,False,w=3)
    shot('41_foto_im_blatt',1); ok('Foto hochgeladen',warte(lambda: d('k:kaffee').get('p') in S.fotos and d('k:kaffee')['p'],12)); tap('Foto ändern',w=1.5); shot('41b_aendern',.3); ok('Galerie auch beim Ändern',da('Foto aus der Galerie')); key(4,2); shot('42_foto_kachel',.8)
    r=S.fotos.get(d('k:kaffee').get('p')); open(O+'/hochgeladen.jpg','wb').write(r or b''); L('  Größe',len(r or b''),'GPS' if b'GPS' in (r or b'')[:3000] or b'Exif' in (r or b'')[:3000] else 'ohne Aufnahmedaten')
    p=find('Topfen',False); hold(*p,2); tap('Foto aufnehmen',w=8); shot('43_kamera',.3); texts()
    for t in ('NEXT','Next','Weiter'):
        if tap(t,w=2): break
    (tap('Shutter',False,w=5) or tap('Shutter button',False,w=5) or key(27,5)); shot('44_kamera',.3); (tap('Done',False,w=5) or tap('OK',False,w=5)); shot('45_kamerafoto',.5); ok('Kamerafoto',warte(lambda: d('k:topfen').get('p') in S.fotos and d('k:topfen')['p'],10)); 
    if 'einkauf' not in sh('dumpsys activity activities | grep -m1 topResumedActivity'): key(4,2); auf(E)
    else: key(4,2)
def kategorien():
    auf(E,2); sw(540,1600,540,700,500,w=1.5); shot('50_kategorien',.5); texts(); tap('Milch, K',False,w=2); shot('51_offen',.5); sw(540,1700,540,1100,400); tap('Hafermilch',False,w=2); ok('aus Kategorie',warte(lambda: d('k:hafermilch').get('o'),6)); shot('52_haken',.3)
    sh(f'dumpsys gfxinfo {E} reset'); [sw(540,1800,540,600,180,w=.35) for _ in range(5)]; [sw(540,700,540,1900,180,w=.35) for _ in range(6)]; L('  Scrollen',re.findall(r'(Total frames[^\n]*|Janky frames:[^\n]*|50th[^\n]*|90th[^\n]*)',sh(f'dumpsys gfxinfo {E}'))); shot('53_oben',.8)
def offline():
    S.aus(); such('Honig'); key(66,2); zu(); shot('60_offline',1); ok('offline sofort sichtbar',da('Honig')); ok('Server weiß nichts',not d('k:honig')); sh(f'am force-stop {E}'); auf(E,9); ok('nach Neustart noch da',da('Honig')); time.sleep(4); shot('61_grau',.3); S.an(); ok('nachgereicht',warte(lambda: d('k:honig').get('o'),45)); time.sleep(3); shot('62_wieder',.3)
def einstellungen():
    tap('Einstellungen',w=2); shot('70_einstellungen',.4); texts(); tap('5',w=1.5); sw(540,1900,540,500,300); shot('71_aussehen',.4); sw(540,600,540,1900,300); key(4,2); shot('72_fuenf',.5); tap('Einstellungen',w=2); tap('3',w=1); key(4,2); shot('73_drei',.5); tap('Einstellungen',w=2); tap('4',w=1); sw(540,1900,540,500,300); tap('Dunkel',w=3); key(4,2); shot('74_dunkel',.8); tap('Einstellungen',w=2); sw(540,1900,540,500,300); tap('Automatisch',w=3); key(4,2)
    sh('settings put system font_scale 1.3'); time.sleep(4); auf(E,2); shot('75_grosse_schrift',.8); sh('settings put system font_scale 1.0'); time.sleep(4); auf(E,2)
    S.st['app']=99; anna('k:brot',n='Brot',c='br',i='brot',o=True); time.sleep(3); tap('Einstellungen',w=2); ok('neue Version wird gemeldet',da('Neue Version laden')); key(4,1.5)
def loeschen():
    p=find('Grillzange',False); hold(*p,2); tap('Artikel löschen',w=2.5); ok('gelöscht',d('e:grillzange')['g'] is True and not da('Grillzange, auf')); shot('76_geloescht',.2)
def raus():
    z.m[0]['g']=True; anna('k:milch',o=True); time.sleep(6); shot('80_entfernt',.3); texts(); ok('entferntes Mitglied sieht nichts mehr',not da('Kaffee')); z.m[0]['g']=False; sh(f'am force-stop {E}'); auf(E,6); ok('wieder dabei, Liste kommt zurück',da('Kaffee')); shot('81_wieder',.3)
for f in (anmeldung,hinzu,live,abhaken,einkaufen,blatt,foto,kategorien,offline,einstellungen,loeschen,ende,raus): step(f)
monkey(1,11,2500); auf(E,3); shot('90_nach_zufall',.5); ok('läuft noch',bool(sh('pidof '+E).strip())); end()
