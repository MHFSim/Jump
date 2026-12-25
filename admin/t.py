from lib import *
import ersatz as S
P0='app.klar.admin'; init(P0)
def ok(n,c,*x): L(('OK     ' if c else 'FEHLT  ')+n,*x)
def shot(n,w=1.2): time.sleep(w); open(f'{O}/{n}.png','wb').write(sp.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout); L(n,'pid',sh('pidof '+P0).strip() or 'TOT')
def da(t): return any(t in n[0] for n in nodes())
def feld():
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml')
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if 'EditText' in a.get('class',''): b=list(map(int,re.findall(r'\d+',a['bounds']))); return (b[0]+b[2])//2,(b[1]+b[3])//2
sp.run(['adb','root']); time.sleep(4); sh('settings put secure show_ime_with_hard_keyboard 0; wm density 480; settings put system font_scale 1.0; cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.threebutton'); time.sleep(3); S.an()
os.remove('/tmp/power.log') if os.path.exists('/tmp/power.log') else None
install('KlarAdmin.apk'); sh('logcat -c')
def anmelden():
    start(w=4); shot('01_login'); texts(); ok('Login-Seite',da('verbinden') or da('Verbinden')); p=feld(); tp(*p,.6); text('ABCD2345'); key(66,.3); zu=sh('dumpsys input_method | grep mInputShown'); 
    if 'mInputShown=true' in zu: key(4,.5)
    tap('Verbinden',w=3); shot('02_dienste'); texts(); ok('Dienste geladen',da('Webserver') and da('Tunnel')); ok('Status läuft',da('läuft'))
def dienste():
    tap('Alles neu starten',w=1.5); shot('03_alles_confirm'); ok('Alles-Abfrage',da('Neu starten')); tap('Abbrechen',w=1)
    # einzelnen Dienst neu starten: Knopf in Webserver-Zeile
    b=None
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml')
    for m in re.finditer(r'<node [^>]*>',sh('cat /sdcard/u.xml')):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if a.get('content-desc')=='Neu starten': bb=list(map(int,re.findall(r'\d+',a['bounds']))); b=((bb[0]+bb[2])//2,(bb[1]+bb[3])//2); break
    if b: tp(*b,1.5); shot('04_dienst_confirm'); tap('Neu starten',w=2.5); ok('Dienst-Neustart gesendet',any(w=='restart' for w,o in S.LOG))
def pc():
    tap('Neu starten',w=1.5); shot('05_reboot_confirm'); texts(); ok('PC-Neustart-Abfrage',da('20 Sekunden')); 
    for n in nodes():
        if n[0]=='Neu starten' and n[2]>1500: tp(n[1],n[2],2.5); break
    ok('Reboot gesendet',os.path.exists('/tmp/power.log') and 'reboot' in open('/tmp/power.log').read())
def docker():
    tap('Docker',w=2); shot('06_docker'); texts(); ok('Container geladen',da('spiel') and da('cache')); tap('cache',w=1.2); shot('07_menu'); ok('Menü (gestoppt→Starten)',da('Starten')); tap('Protokoll ansehen',w=2); shot('08_logs'); ok('Logs',da('Protokoll fuer')); key(4,1)
def auslastung():
    tap('Auslastung',w=2); shot('09_auslastung'); texts(); ok('Auslastung',da('Prozessor') and da('Arbeitsspeicher') and da('Laufwerk C:'))
def mehr():
    tap('Mehr',w=1.5); shot('10_mehr'); ok('Abmelden da',da('abmelden')); tap('Dieses Handy abmelden',w=1.5); tap('Abmelden',w=2.5); shot('11_abgemeldet'); ok('wieder Login',da('Verbinden'))
for f in (anmelden,dienste,pc,docker,auslastung,mehr): step(f)
sh('am force-stop '+P0); start(w=3); monkey(1,4,1200); L('Absturz:',sh('logcat -d -b crash | grep -c "app.klar.admin"').strip()); end()
