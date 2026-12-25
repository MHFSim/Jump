from lib import *
P0='app.klar.galerie'; init(P0); D='/sdcard/DCIM/Camera/'
def adb(*a): return sp.run(['adb',*a],capture_output=True,text=True,timeout=200)
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def da(t): return any(t in n[0] for n in nodes())
def shot(n,w=1.2): time.sleep(w); open(f'{O}/{n}.png','wb').write(sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout); L(n,'pid',sh('pidof '+P0).strip() or 'TOT')
def scan(): sh('content call --uri content://media --method scan_volume --arg external_primary',200)
def tiles(): return [(n,x,y) for n,x,y in nodes() if re.match(r'(Foto|Video|Screenshot),',n)]
def rect(n):
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml')
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if a.get('content-desc','').startswith(n): return list(map(int,re.findall(r'\d+',a['bounds'])))
def oeffne(x,edit=True):
    sh('am force-stop '+P0); start(w=3); tap('Suchen'); text(x); key(66,1.5); r=tiles(); L('  Treffer',[z[0] for z in r][:4]); tp(r[-1][1],r[-1][2],2.5)
    if edit: tap('Bearbeiten',w=3)
def liste(): return set(sh('ls '+D).split())
def speichern(n):
    v=liste(); tap('Speichern',w=1.2); tap('Als Kopie speichern',w=5); z=sorted(liste()-v); ok('gespeichert '+n,len(z)==1,z)
    if z: adb('pull',D+z[0],f'{O}/{n}.jpg')
    L('  ',sh('logcat -d -s klar | grep -E "HDR|Export" | tail -2').strip()[-200:])
sp.run(['adb','root']); time.sleep(4); sh('settings put secure show_ime_with_hard_keyboard 0; settings put secure stylus_handwriting_enabled 0; wm density 480; settings put system font_scale 1.15; cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3)
sh('mkdir -p '+D); [adb('push','b/'+a,D+b) for a,b in (('HDR_1.jpg','leuchtet.jpg'),('HDR_6.jpg','hochkant.jpg'),('HDR_1.jpg','ersetzen.jpg'),('PERSON.jpg','normal.jpg'))]; scan(); install('KlarGalerie.apk'); [sh(f'pm grant {P0} android.permission.{p}') for p in ('READ_MEDIA_IMAGES','READ_MEDIA_VIDEO','ACCESS_MEDIA_LOCATION')]; sh('logcat -c')
def ansehen():
    oeffne('leuchtet',False); shot('01_betrachter'); texts(); ok('HDR gekennzeichnet',da('·  HDR')); L('  Farbmodus',sh(f'dumpsys window windows | grep -iE "colorMode" | sort | uniq -c')[:300]); tap('Mehr'); shot('02_mehr'); tap('In anderer App öffnen',w=3); shot('03_auswahl'); texts(); L('oben',sh('dumpsys activity activities | grep -m1 topResumedActivity')[-100:]); key(4); key(4)
    oeffne('normal',False); ok('normales Foto ohne HDR',not da('·  HDR'))
def schnitt(): oeffne('leuchtet'); tap('1:1',w=1); tap('Drehen',w=1); shot('10_schnitt'); speichern('a_schnitt'); shot('11_ergebnis'); ok('Kopie ist HDR',da('·  HDR'))
def hoch(): oeffne('hochkant'); tap('Spiegeln',w=1); speichern('b_hochkant')
def staerke():
    oeffne('leuchtet'); tap('Anpassen',w=1); shot('20_anpassen'); ok('HDR im Editor',find('HDR') is not None); tap('HDR',w=1); b=rect('HDR 1'); L(b); y=(b[1]+b[3])//2; sh(f'input swipe 400 {y} 700 {y} 600'); time.sleep(1); shot('21_regler'); texts(); speichern('c_staerke')
    oeffne('leuchtet'); tap('Anpassen',w=1); tap('HDR',w=1); [sh(f'input swipe 200 {y} 1000 {y} 500') for _ in range(4)]; shot('22_null'); speichern('d_ohne')
def verdeckt():
    oeffne('leuchtet'); tap('Verpixeln',w=1); b=rect('Bildfläche'); w=1040; h=w*3/4; x0=540-w/2; y0=(b[1]+b[3])/2-h/2
    for k in range(4): y=int(y0+h*(.56+k*.045)); sh(f'input swipe {int(x0+w*.05)} {y} {int(x0+w*.75)} {y} 900'); time.sleep(.5)
    shot('30_verpixelt'); speichern('e_verpixelt')
def zeichnen(): oeffne('leuchtet'); tap('Zeichnen',w=1); sh('input swipe 600 900 1000 900 700'); time.sleep(1); tap('Anpassen',w=1); tap('Helligkeit',w=.6); b=rect('Helligkeit'); y=(b[1]+b[3])//2; sh(f'input swipe 540 {y} 400 {y} 500'); shot('40_zeichnen'); speichern('f_zeichnen')
def ersetzen(): oeffne('ersetzen'); tap('Drehen',w=1); tap('Speichern',w=1.2); tap('Original ersetzen',w=3); [tap(z,w=4) for z in ('Allow','Zulassen') if find(z)][:1]; shot('50_ersetzt'); adb('pull',D+'ersetzen.jpg',O+'/g_ersetzt.jpg'); L(sh('logcat -d -s klar | tail -4'))
def normal(): oeffne('normal'); tap('Anpassen',w=1); ok('kein HDR bei normalem Foto',find('HDR') is None); tap('Zuschneiden',w=1); tap('Drehen',w=1); speichern('h_normal')
for f in (ansehen,schnitt,hoch,staerke,verdeckt,zeichnen,ersetzen,normal): step(f)
sh('am force-stop '+P0); start(w=3); monkey(1,3,1500); L('Absturz:',sh('logcat -d -b crash | grep -c "app.klar.galerie"').strip()); end()
