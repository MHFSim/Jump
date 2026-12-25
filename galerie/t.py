from lib import *
P0='app.klar.galerie'; init(P0); DC='/sdcard/DCIM/Camera/'
def adb(*a): return sp.run(['adb',*a],capture_output=True,text=True,timeout=200)
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def shot(n,w=1.2): time.sleep(w); open(f'{O}/{n}.png','wb').write(sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout); L(n,'pid',sh('pidof '+P0).strip() or 'TOT')
def da(t): return any(t in n[0] for n in nodes())
def allnodes():
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml'); r=[]
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0))); b=list(map(int,re.findall(r'\d+',a.get('bounds','0 0 0 0'))))[:4]
        r.append((a.get('text',''),a.get('content-desc',''),a.get('class',''),a.get('clickable',''),b))
    return r
def pickfirst():
    time.sleep(3.5)
    for t,desc,cls,clk,b in allnodes():
        if ('Photo' in desc or 'Foto' in desc or 'Bild' in desc) and b[2]>b[0]:
            x,y=(b[0]+b[2])//2,(b[1]+b[3])//2; L('  Picker tippt',desc[:30],x,y); sh(f'input tap {x} {y}'); time.sleep(3.5); [tap('Hinzufügen',w=1) for _ in range(1) if da('Hinzufügen')]; [tap('Add',w=1) for _ in range(1) if da('Add')]; return True
    # Fallback: erstes quadratisches ImageView im Raster
    for t,desc,cls,clk,b in allnodes():
        if 'ImageView' in cls and b[2]-b[0]>150 and abs((b[2]-b[0])-(b[3]-b[1]))<80 and b[1]>300:
            x,y=(b[0]+b[2])//2,(b[1]+b[3])//2; L('  Picker Fallback',x,y); sh(f'input tap {x} {y}'); time.sleep(2.5); return True
    L('  PICKER: nichts gefunden',[(d or t,c) for t,d,c,k,bb in allnodes()][:14]); return False
sp.run(['adb','root']); time.sleep(4); sh('settings put secure show_ime_with_hard_keyboard 0; wm density 480; settings put system font_scale 1.0; cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3)
sh('mkdir -p '+DC); [adb('push','b/'+f,DC+f) for f in ('beleg1.jpg','beleg2.jpg')]; sh('content call --uri content://media --method scan_volume --arg external_primary',120)
install('KlarGalerie.apk'); [sh(f'pm grant {P0} android.permission.{p}') for p in ('READ_MEDIA_IMAGES','READ_MEDIA_VIDEO','ACCESS_MEDIA_LOCATION')]; sh('logcat -c')
def scannen():
    [tap('Wait',w=1) for _ in range(2) if da('Wait')]
    start(w=4); shot('01_fotos'); ok('Scan-Knopf da',da('Scannen')); tap('Scannen',w=1.5); shot('02_quelle'); texts(); 
    if not tap('Aus Galerie wählen',w=2): ok('Quelle-Dialog',False); return
    shot('03_picker'); 
    if not pickfirst(): return
    shot('10_ecken'); texts(); ok('Ecken-Ansicht',da('Ecken anpassen')); tap('Automatisch',w=1.2); shot('11_auto'); tap('Alles',w=1.2); shot('12_alles'); tap('Automatisch',w=1)
    # eine Ecke ziehen (blind, oben links Bereich)
    sh('input swipe 300 500 420 640 600'); shot('13_gezogen',.4)
    tap('Weiter',w=1.5); shot('20_ueberblick'); texts(); ok('Überblick',da('Seite') or da('Speichern'))
    for f in ('Graustufen','S/W','Aufhellen','Farbe'): tap(f,w=1.2); shot('f_'+f.replace('/',''))
    tap('S/W',w=1)
    # zweite Seite
    tap('Seite',w=1.5); shot('30_quelle2'); 
    if tap('Aus Galerie wählen',w=2):
        if pickfirst(): tap('Weiter',w=2); shot('31_zwei_seiten'); ok('zwei Seiten',da('2 Seiten'))
    v=sorted(sh('ls "/sdcard/Documents/Klar Scanner"').split()) if da('Speichern') else []
    tap('Speichern',w=4); shot('40_gespeichert'); texts()
    n=sorted(sh('ls "/sdcard/Documents/Klar Scanner" 2>/dev/null').split())
    ok('PDF gespeichert',any(x.endswith('.pdf') for x in n),n)
    p=[x for x in n if x.endswith('.pdf')]
    if p: adb('pull',f'/sdcard/Documents/Klar Scanner/{p[-1]}',f'{O}/scan.pdf')
    tap('Seiten auch als Bilder',w=3); b=sh('ls "/sdcard/Pictures/Klar Scanner" 2>/dev/null').split(); ok('auch als JPG',len(b)>=1,b)
step(scannen)
sh('am force-stop '+P0); start(w=3); monkey(1,4,1200); L('Absturz:',sh('logcat -d -b crash | grep -c "app.klar.galerie"').strip()); end()
