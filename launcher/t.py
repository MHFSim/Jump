import json,itertools
from lib import *
P='app.klar.launcher'; init(P); D='/data/data/'+P
def jshot(n,w=1.2):
    time.sleep(w); sh('screencap -p /sdcard/s.png'); sp.run(['adb','pull','/sdcard/s.png',f'{O}/{n}.png'],capture_output=True)
    try:
        from PIL import Image; Image.open(f'{O}/{n}.png').convert('RGB').resize((540,1200)).save(f'{O}/{n}.jpg',quality=72); os.remove(f'{O}/{n}.png')
    except Exception as e: pass
    L(n,'pid',sh('pidof '+P).strip(),re.sub(r'.*u0 ','',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()))
shot=jshot
def bnodes():
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml'); x=sh('cat /sdcard/u.xml'); r=[]
    for m in re.finditer(r'<node [^>]*>',x):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0))); b=list(map(int,re.findall(r'\d+',a.get('bounds','0 0 0 0'))))[:4]
        for k in {a.get('text',''),a.get('content-desc','')}-{''}: r.append((k,b))
    return r
def box(t,nr=0):
    l=[b for n,b in bnodes() if n==t and b[2]>b[0] and 0<=b[0]<1080]
    if len(l)<=nr: L('NICHT GEFUNDEN',t); return None
    return l[nr]
def mid(b): return ((b[0]+b[2])//2,(b[1]+b[3])//2)
def lay(tag):
    try: o=json.loads(sh(f'cat {D}/files/layout.json'))
    except Exception as e: L('LAGE',tag,'nicht lesbar',repr(e)); return None
    L('LAGE',tag,'u',o.get('u'),'Seiten',o.get('pages'))
    for i in o['items']: L('   ',i['t'],'S',i['p'],'x',i['x'],'y',i['y'],i['w'],'x',i['h'],(i.get('n') or i.get('k') or '')[:34],'look' if 'o' in i else '','Stapel '+str([c['t'] for c in i['c']]) if 'c' in i else '')
    return o
def pruef(o,tag,cols=5,rows=6):
    """nichts überlappt, alles im Raster"""
    if not o: return
    U=o.get('u',1); f=[]
    for p in range(o['pages']):
        l=[i for i in o['items'] if i['p']==p]
        for i in l:
            if i['x']<0 or i['y']<0 or i['x']+i['w']>cols*U or i['y']+i['h']>rows*U: f.append(('ausserhalb',i['t'],i['x'],i['y'],i['w'],i['h']))
            if i['t'] in ('app','folder','pin') and (i['x']%U or i['y']%U or i['w']!=U or i['h']!=U): f.append(('schief',i['t'],i['x'],i['y']))
        for a,b in itertools.combinations(l,2):
            if a['x']<b['x']+b['w'] and b['x']<a['x']+a['w'] and a['y']<b['y']+b['h'] and b['y']<a['y']+a['h']: f.append(('ueberlappt',a['t'],a.get('n'),b['t'],b.get('n')))
    L('PRUEFUNG',tag,'OK' if not f else 'FEHLER '+str(f))
def drag(a,b,c,d,n=None,ziel_warten=0.6):
    sh(f'input motionevent DOWN {a} {b}; sleep 0.9; input motionevent MOVE {a} {b+50}; input motionevent MOVE {(a+c)//2} {(b+d)//2}; input motionevent MOVE {c} {d+8}; sleep 0.1; input motionevent MOVE {c} {d}; sleep {ziel_warten}; input motionevent MOVE {c} {d}')
    if n: shot(n,.2)
    sh(f'input motionevent UP {c} {d}'); time.sleep(1.3)
def dismiss():
    for k in range(3):
        p=find('Nicht jetzt')
        if not p: return
        tp(*p,2)
def heim(): key(4,.6); key(3,1.2)
def roh():
    try: return json.loads(sh(f'cat {D}/files/layout.json'))
    except Exception as e: return None
def frei():
    """Mitte eines freien Feldes auf der Seite des zuletzt angelegten Elements"""
    o=roh()
    if not o: return (980,1850)
    U=o.get('u',1); pg=[i for i in o['items'] if i['p']>=0][-1]['p'] if SEITE is None else SEITE; occ=set()
    for i in o['items']:
        if i['p']==pg:
            for x in range(i['x']//U,-(-(i['x']+i['w'])//U)):
                for y in range(i['y']//U,-(-(i['y']+i['h'])//U)): occ.add((x,y))
    for y in (5,4,3,2,1,0):
        for x in (4,3,2,1,0):
            if (x,y) not in occ: return (117+216*x,1515+(y-4)*307)
    L('  kein freies Feld auf Seite',pg); return None
SEITE=0
def leer(t,w=2):
    if SEITE is None:
        for k in range(4): sw(600,1650,60,1650,180,w=1.2)
    f=frei()
    if not f: return None
    hold(*f); time.sleep(.8); return tap(t,w=w)
def menue(name,punkt,nr=0,w=2):
    b=box(name,nr)
    if not b: return None
    hold(*mid(b)); time.sleep(.6); return tap(punkt,w=w)

sp.run(['adb','root'],capture_output=True); time.sleep(5); sp.run(['adb','wait-for-device'],timeout=60)
KURZ=True; ALT=False
for _ in range(6):
    install('alt.apk' if ALT else 'neu.apk'); sh('cmd role add-role-holder android.app.role.HOME '+P); time.sleep(3)
    if 'klar' in sh('cmd role get-role-holders android.app.role.HOME'): break
    time.sleep(10)
sh('logcat -c'); key(3,8); shot('01_willkommen',0); tap('Los geht’s'); time.sleep(5); key(3,3); tap('Fertig'); dismiss(); texts()

def fuellen():
    hold(540,400); time.sleep(.6); shot('01b_uhr_menue',.3); tap('Entfernen',w=2)
    leer('Apps hinzufügen',2.5); tap('Calendar'); tap('Camera'); tap('Clock'); tap('Fertig',w=2.5)
    leer('Widgets',2.5); shot('02_widgets',.5); texts(); tap('Akku',w=2.5); heim()
    leer('Widgets',2.5); sw(540,1900,540,1100,400); tap('Notiz',w=2.5); heim(); shot('03_gefuellt',.5)
step(fuellen); alt=lay('vorher')
if ALT:
    install('neu.apk'); time.sleep(3); key(3,8); dismiss(); shot('04_nach_update',1); menue('Widget Akku','Aussehen'); tap('Fertig',w=2); neu=lay('nach Update'); pruef(neu,'nach Update')
    try:
        bad=[(a['t'],a['p'],a['x'],a['y'],b['x'],b['y'],b['w'],b['h']) for a,b in zip(alt['items'],neu['items']) if a['p']>=0 and (b['x'],b['y'],b['w'],b['h'])!=(a['x']*4,a['y']*4,a['w']*4,a['h']*4) or a['p']<0 and (b['x'],b['y'])!=(a['x'],a['y'])]
        L('UMZUG','OK' if not bad and len(alt['items'])==len(neu['items']) else 'FEHLER '+str(bad), len(alt['items']),len(neu['items']))
    except Exception as e: L('UMZUG FEHLER',repr(e))
else: pruef(alt,'frisch')

def schieben():
    n=box('Widget Notiz'); c=find('Calendar'); L('  Notiz',n,'Calendar',c)
    drag(c[0],c[1],*mid(n),'10_app_auf_widget'); shot('11_app_abgelegt',.5); pruef(lay('App auf Widget'),'App auf Widget')
    a=box('Widget Akku'); c=find('Camera'); L('  Akku',a,'Camera',c)
    drag(*mid(a),c[0],c[1],'12_widget_auf_app'); shot('13_widget_abgelegt',.5); pruef(lay('Widget auf App'),'Widget auf App')
    n=box('Widget Notiz'); m=mid(n); drag(m[0],m[1],m[0]+135,m[1]+110,'14_halbes_feld'); pruef(lay('halbes Feld'),'halbes Feld')
def groesse():
    menue('Widget Notiz','Größe ändern'); shot('20_groesse',.5); texts()
    for t in ['Breite größer','Breite größer','Höhe größer','Breite kleiner']: tap(t,w=.8)
    shot('21_knoepfe',.5); n=box('Widget Notiz'); L('  Notiz',n)
    if n: sh(f'input swipe {n[2]-4} {n[3]-4} {min(1040,n[2]+330)} {n[3]+330} 900'); shot('22_ecke_gezogen',.8); n=box('Widget Notiz'); L('  Notiz',n)
    if n: sh(f'input swipe {n[0]+4} {(n[1]+n[3])//2} {n[0]+230} {(n[1]+n[3])//2} 900'); shot('23_seite_gezogen',.8)
    tap('Fertig',w=1.5); shot('24_fertig',.5); pruef(lay('Größe'),'Größe')
def aussehen():
    menue('Widget Notiz','Aussehen'); shot('30_aussehen',.5); texts(); tap('Ohne Glas',w=1)
    for t,x in [('Eckenradius',.2),('Abstand',.9),('Deckkraft',.5)]:
        b=box(t,1)
        if b: tp(int(b[0]+(b[2]-b[0])*x),(b[1]+b[3])//2,.8)
    shot('31_geaendert',.5); tap('Fertig',w=1.5); shot('32_aussehen_fertig',.5); lay('Aussehen')
    menue('Widget Notiz','Aussehen'); tap('Zurücksetzen',w=1.5); shot('33_zurueckgesetzt',.5); lay('zurückgesetzt')
def doppelt():
    menue('Widget Akku','Duplizieren'); shot('40_dupliziert',.8); pruef(lay('Duplizieren'),'Duplizieren')
def stapel():
    menue('Widget Notiz','Stapeln'); shot('50_stapeln',.5); tap('Aufgaben',w=2.5); heim(); shot('51_stapel',.5); o=lay('Stapel'); pruef(o,'Stapel')
    b=box('Widget-Stapel'); L('  Stapel',b)
    if b: m=mid(b); sw(b[2]-30,m[1],b[0]+30,m[1],200,w=1.5); shot('52_gewischt',.5); lay('gewischt'); sw(b[0]+30,m[1],b[2]-30,m[1],200,w=1.5); shot('53_zurueck',.5)
    a=box('Widget Akku'); b=box('Widget-Stapel')
    if a and b: drag(*mid(a),*mid(b),'54_auf_stapel'); shot('55_im_stapel',.5); pruef(lay('in Stapel gezogen'),'in Stapel gezogen')
    menue('Widget-Stapel','Größe ändern'); tap('Höhe größer',w=.8); shot('56_stapel_groesse',.5); tap('Fertig',w=1.5)
    menue('Widget-Stapel','Aus Stapel lösen'); shot('57_geloest',.8); pruef(lay('gelöst'),'gelöst')
def raster():
    sh(f'am start -n {P}/.Settings --es page home'); time.sleep(2.5); texts()
    for k in range(6):
        if find('Widget-Raster'): break
        sw(540,1900,540,900,400)
    shot('60_raster',.5); texts(); tap('Viertel-Felder',w=1); shot('61_viertel',.5); heim()
    n=box('Widget Notiz') or box('Widget Akku')
    if n: m=mid(n); drag(m[0],m[1],m[0]+60,m[1]+55,'62_viertel_ziehen'); pruef(lay('Viertel'),'Viertel')
def fremd():
    # erst auf Seite 1 Platz schaffen: die doppelten Akku-Widgets entfernen
    for k in range(2):
        if box('Widget Akku'): menue('Widget Akku','Entfernen',w=1.5)
    leer('Widgets',2.5); sw(540,1900,540,700,400); sw(540,1900,540,700,400); sw(540,1900,540,700,400); shot('70_weitere',.5); texts(); gtap('Clock'); shot('71_clock',.5); texts(); tp(540,900,3); shot('72_gewaehlt',.5); texts()
    for t in ['Create','Allow','Erstellen']:
        if tap(t,w=3): break
    time.sleep(2); shot('73_fremd',.8); pruef(lay('fremdes Widget'),'fremdes Widget')
    menue('Widget','Größe ändern'); tap('Breite größer',w=.8); tap('Höhe größer',w=.8); shot('74_fremd_groesse',.6); tap('Fertig',w=1.5); pruef(lay('fremd Größe'),'fremd Größe')
def gtap(name,w=2.5):
    """in einem Blatt nach unten suchen und antippen"""
    for k in range(7):
        l=[(x,y) for n,x,y in nodes() if n==name and 260<y<2180]
        if l: tp(l[0][0],l[0][1],w); return True
        sw(540,1800,540,1000,500)
    L('NICHT GEFUNDEN',name); return False
def neue_seite():
    """eine leere Seite, damit neue Widgets Platz haben"""
    for k in range(6): sw(950,1300,150,1300,200,w=1.2)
def daten():
    for f,p,a in [('KlarKalender.apk','app.klar.kalender','.Main'),('KlarEinkauf.apk','app.klar.einkauf','.Main')]:
        install(f); sh(f'am start -n {p}/{a}'); time.sleep(5); sh('am force-stop '+p)
    d='{&quot;g&quot;:0,&quot;p&quot;:&quot;TTNNFFFF&quot;,&quot;a&quot;:20000,&quot;s&quot;:2,&quot;n&quot;:[&quot;A&quot;,&quot;B&quot;,&quot;C&quot;,&quot;D&quot;],&quot;t&quot;:[420,1140,1140,420],&quot;x&quot;:{}}'
    f='/data/data/app.klar.kalender/shared_prefs/app.xml'; open('p.sh','w').write(f"""if [ -f {f} ]; then grep -v 'name="dienst"' {f} | sed 's#<map */>#<map></map>#; s#</map>#<string name="dienst">{d.replace('&',chr(92)+'&')}</string></map>#' > /data/local/tmp/a.xml; cat /data/local/tmp/a.xml > {f}; else echo '<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><string name="dienst">{d}</string></map>' > {f}; fi\n""")
    li=json.dumps({'since':0,'pending':[],'uploads':[],'items':[{'k':'e:%d'%n,'n':x,'c':'ei','i':'','q':q,'p':'','o':True,'g':False,'b':0,'a':0,'w':w} for n,(x,q,w) in enumerate([('Milch','2 l',False),('Brot','',False),('Äpfel','1 kg',False),('Butter','',True),('Kaffee','',False),('Nudeln','2',False),('Tomaten','',False)])]})
    open('liste.json','w').write(li); sp.run(['adb','push','p.sh','/data/local/tmp/p.sh'],capture_output=True); sp.run(['adb','push','liste.json','/data/local/tmp/liste.json'],capture_output=True)
    sh('sh /data/local/tmp/p.sh; cp /data/local/tmp/liste.json /data/data/app.klar.einkauf/files/liste.json')
    for p in ['app.klar.kalender','app.klar.einkauf']: sh(f'chown -R $(stat -c %u:%g /data/data/{p}) /data/data/{p}/shared_prefs /data/data/{p}/files; restorecon -R /data/data/{p}')
    X='ls -la /data/data/app.klar.kalender/shared_prefs; cat /data/data/app.klar.kalender/shared_prefs/app.xml'; L('  XML',sh(X)); L('  sh',sp.run(['adb','shell','sh -x /data/local/tmp/p.sh'],capture_output=True,text=True))
    L('  XML2',sh(X)); L('  Dienst',sh('content call --uri content://app.klar.kalender.link --method dienst')[:160]); L('  Liste',sh('content call --uri content://app.klar.einkauf.link --method liste')[:160])
def wetter():
    leer('Widgets',2.5); gtap('Wetter'); shot('100_wetter_leer',.8); b=box('Widget Wetter'); L('  Wetter',b)
    if not b: return
    tp(*mid(b),2); shot('101_ort',.5); text('Wien'); tap('Suchen',w=6); shot('102_treffer',.5); texts(); tap('Bundesland Wien, Österreich',w=7); shot('103_wetter',1); L('  prefs',sh(f'grep -c wx_ {D}/shared_prefs/*.xml'))
    b=box('Widget Wetter'); tp(*mid(b),2); shot('104_vorhersage',.5); texts(); tap('Fertig'); menue('Widget Wetter','Größe ändern'); tap('Höhe größer',w=.6); tap('Höhe größer',w=.6); tap('Breite größer',w=.6); tap('Breite größer',w=.6); tap('Breite größer',w=.6); tap('Breite größer',w=.6); tap('Fertig',w=1.5); shot('105_wetter_gross',.8); pruef(lay('Wetter'),'Wetter')
def dienst():
    leer('Widgets',2.5); gtap('Dienstplan'); shot('110_dienst',1.5); menue('Widget Dienstplan','Größe ändern'); tap('Breite größer',w=.6); tap('Breite größer',w=.6); tap('Breite größer',w=.6); tap('Breite größer',w=.6); tap('Fertig',w=1.5); shot('111_dienst_breit',.8)
    key(3,1.5); leer('Widgets',2.5); gtap('Einkauf'); shot('112_einkauf',1.5); pruef(lay('Dienst und Einkauf'),'Dienst und Einkauf')
    b=box('Widget Einkauf')
    if b: tp(*mid(b),3); shot('113_einkauf_offen',.5); heim(); heim()
def xml(): L(sh('cat /data/data/app.klar.kalender/shared_prefs/app.xml')); L(sh(f'grep -o "xDuty[^/]*" {D}/shared_prefs/*.xml')); L(sh('logcat -d | grep -i "kalender" | tail -40'))
def punkte():
    sh('cmd notification allow_listener app.klar.launcher/app.klar.launcher.Notes'); sh(f'am start -n {P}/.Settings --es page home'); time.sleep(2.5)
    for k in range(6):
        if find('Benachrichtigungspunkte'): break
        sw(540,1900,540,1100,400)
    tap('Anzahl',w=1); shot('120_punkte_einstellung',.5); heim(); heim()
    leer('Apps hinzufügen',2.5); gtap('Messages',1); tap('Fertig',w=2.5)
    sp.run(['adb','emu','sms','send','06641234567','Hallo'],capture_output=True); time.sleep(1); sp.run(['adb','emu','sms','send','06641234567','Zweite'],capture_output=True); time.sleep(6); key(3,2); shot('121_punkte',1)
    L('  Meldungen',sh('dumpsys notification --noredact | grep -c "NotificationRecord"').strip(), sh('dumpsys notification | grep -A3 "Live notification listeners" | head -5'))
def wischen():
    b=box('Camera') or box('Calendar')
    if not b: return
    hold(*mid(b)); time.sleep(.6); shot('130_appmenue',.3); texts(); tap('Bearbeiten',w=2); shot('131_bearbeiten',.5); texts(); tap('Wischen nach unten',w=2); shot('132_wischen',.5); texts(); tap('Aktion',w=2); shot('133_aktionen',.5); tap('Einstellungen',w=2); heim(); heim(); shot('134_zeichen',.5)
    b=box('Camera') or box('Calendar'); m=mid(b); sw(m[0],m[1],m[0],m[1]+320,180,w=2.5); shot('135_gewischt',.5); L('  oben',sh('dumpsys activity activities | grep -m1 topResumedActivity').strip()[-70:]); heim(); heim()
for f in ([daten,dienst,xml] if KURZ else [schieben,groesse,aussehen,doppelt,stapel,raster,fremd,daten,wetter,dienst,punkte,wischen]):
    step(f); heim(); heim()
shot('80_vor_zufall',.5)
for n,seed in enumerate([43] if KURZ else [41,42]):
    monkey(n+1,seed,1500); key(3,3); dismiss(); pruef(lay('Zufall '+str(n+1)),'Zufall '+str(n+1)); shot('8'+str(n+1)+'_nach_zufall',1)
sh('am force-stop '+P); key(3,6); dismiss(); shot('90_neustart',1); pruef(lay('Neustart'),'Neustart')
end()
