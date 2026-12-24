import subprocess as sp,sys,time,json,re,os,urllib.request,traceback,xml.etree.ElementTree as ET
import websocket
API=sys.argv[1]; O=f'out/{API}'; os.makedirs(O,exist_ok=True); PK='app.mitschrift'; log=[]
def sh(c,t=60):
    try: return sp.run(c,shell=True,capture_output=True,text=True,timeout=t).stdout.strip()
    except sp.TimeoutExpired: return ''
adb=lambda c,t=60: sh('adb shell "'+c.replace('"','\\"')+'"',t)
def say(n,ok,x=''): log.append(f"{'ok    ' if ok else 'FEHLER'} {n} {x if not ok else ''}".rstrip()); print(log[-1],flush=True)
def shot(n):
    sh(f'adb exec-out screencap -p > {O}/{n}.png',30)
    from PIL import Image
    try: im=Image.open(f'{O}/{n}.png').convert('RGB'); im.resize((im.width//2,im.height//2)).save(f'{O}/{n}.jpg',quality=80); os.remove(f'{O}/{n}.png')
    except Exception as e: print('shot',e)
class C:
    def __init__(s): s.ws=None
    def on(s,tries=30):
        for i in range(tries):
            try:
                pid=adb('pidof '+PK).split()[0]; sh(f'adb forward tcp:9333 localabstract:webview_devtools_remote_{pid}')
                l=json.load(urllib.request.urlopen('http://localhost:9333/json',timeout=5)); u=[x for x in l if 'index.html' in x['url']][0]['webSocketDebuggerUrl']
                s.ws=websocket.create_connection(u,timeout=30,suppress_origin=True); s.id=0
                if s.js('typeof S')=='object': return True
            except Exception as e: err=e
            time.sleep(1)
        raise Exception('Keine Verbindung: '+str(err))
    def js(s,c):
        s.id+=1; s.ws.send(json.dumps({'id':s.id,'method':'Runtime.evaluate','params':{'expression':c,'returnByValue':True,'awaitPromise':True,'userGesture':True}}))
        while 1:
            r=json.loads(s.ws.recv())
            if r.get('id')==s.id:
                r=r['result']; 
                if 'exceptionDetails' in r: raise Exception(r['exceptionDetails'].get('exception',{}).get('description','JS-Fehler')[:300])
                return r['result'].get('value')
    def click(s,sel):
        r=s.js(f"(()=>{{const e=$({json.dumps(sel)});if(!e)return 0;e.click();return 1}})()"); 
        if not r: raise Exception('nicht da: '+sel)
        time.sleep(.5)
    def pos(s,sel): return s.js(f"(()=>{{const r=$({json.dumps(sel)}).getBoundingClientRect(),d=devicePixelRatio;return[(r.left+r.width/2)*d,(r.top+r.height/2)*d]}})()")
c=C()
def ui():
    for _ in range(4):
        adb('uiautomator dump /sdcard/u.xml',25); x=sh('adb exec-out cat /sdcard/u.xml')
        try: return [n.attrib for n in ET.fromstring(x).iter('node')]
        except Exception: time.sleep(1)
    return []
def tapui(rx,wait=10,last=False):
    t0=time.time()
    while time.time()-t0<wait:
        l=[n for n in ui() if re.search(rx,n.get('text','')+'|'+n.get('content-desc','')+'|'+n.get('resource-id',''),re.I)]
        if l:
            n=l[-1] if last else l[0]; a=list(map(int,re.findall(r'\d+',n['bounds']))); adb(f'input tap {(a[0]+a[2])//2} {(a[1]+a[3])//2}'); time.sleep(1); return True
        time.sleep(.7)
    return False
def start(extra=''): adb(f'am start -n {PK}/.MainActivity {extra}'); time.sleep(2)
def step(n):
    def d(f):
        try: f()
        except Exception as e: say(n,False,str(e)[:300]); traceback.print_exc(); shot('fehler_'+re.sub(r'\W+','_',n))
    return d
adb('settings put system screen_off_timeout 1800000'); adb('svc power stayon true'); adb('settings put secure show_ime_with_hard_keyboard 1'); adb('setprop persist.sys.locale de-AT'); 
sh('adb root'); time.sleep(3); sh('adb wait-for-device'); adb('cmd locale set-app-locales '+PK+' --locales de-AT'); adb('settings put system time_12_24 24')
print(sh('adb install -r Mitschrift-test.apk',120)); adb('logcat -c')

@step('Start ohne Bildschirmsperre')
def _():
    start(); c.on(); shot('01_start'); say('Startseite da',c.js("!!$('#lock')&&!S.set.onboard")); say('Kein Internet im Paket','INTERNET' not in adb(f'dumpsys package {PK} | grep permission.INTERNET'))
    c.click('[data-a=ob1]'); c.click('[data-a=sg][data-v=C]'); shot('02_dienst'); c.click('[data-a=ob2]'); time.sleep(1); shot('03_leer'); say('Eingerichtet',c.js("S.set.onboard&&!!$('.empty')")); say('Abstand oben gesetzt',c.js("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sat'))>15"))
@step('Schreiben mit Tastatur')
def _():
    c.click('#add [data-a=new]'); time.sleep(1); x,y=c.pos('#txt'); adb(f'input tap {int(x)} {int(y)}'); time.sleep(2); adb('input text Heute%sum%s9:15%shat%sMile%sangerufen'); time.sleep(1.5); shot('04_tastatur')
    say('Tastatur-Text kommt an',c.js("D.text").startswith('Heute um 9:15'),c.js("D.text")); say('Leiste über der Tastatur',c.js("document.body.classList.contains('kb')&&$('#tools').getBoundingClientRect().bottom<=innerHeight+1"),c.js("[document.body.className,$('#tools').getBoundingClientRect().bottom,innerHeight].join()"))
    adb('input keyevent 4'); time.sleep(1); c.click('#types [data-v=vorfall]'); c.click('[data-a=stime]'); c.click('#secs [data-a=wquote]'); c.js("(()=>{const q=$('[data-q]');q.value='Das war immer so.';q.dispatchEvent(new Event('input',{bubbles:true}))})()"); c.click('[data-a=wpick][data-v=people]'); c.js("(()=>{const q=$('#pq');q.value='Mile Živković';q.dispatchEvent(new Event('input',{bubbles:true}))})()"); c.click('[data-a=pnew]'); time.sleep(1); shot('05_vorfall'); c.click('[data-a=wsave]'); time.sleep(1); shot('06_chronik'); say('Gespeichert',c.js("live().length===1&&hm(live()[0].cur.at)==='09:15'"))
@step('Neustart der App')
def _():
    adb('am force-stop '+PK); start(); c.on(); say('Daten nach Neustart da',c.js("live().length===1&&pname(live()[0].cur.people[0])==='Mile Živković'")); r=adb(f'run-as {PK} cat files/data/journal.bin | grep -c -a Mile'); say('Datei verschlüsselt',r.strip()=='0',r); say('Prüfkette',c.js("N.verify()")=='0')
@step('Zurück-Taste')
def _():
    c.js("go('kalender');A.settings()"); time.sleep(1); shot('07_einstellungen'); adb('input keyevent 4'); time.sleep(1); a=c.js("stack.length"); adb('input keyevent 4'); time.sleep(1); b=c.js("tab"); say('Zurück schließt Seite, dann Chronik',a==0 and b=='chronik',f'{a} {b}'); adb('input keyevent 4'); time.sleep(1.5); say('Zurück verlässt die App',PK not in adb('dumpsys activity activities | grep -m1 -E "topResumedActivity|mResumedActivity"')); start(); c.on()
@step('Teilen aus anderer App')
def _():
    adb(f"am start -a android.intent.action.SEND -t text/plain --es android.intent.extra.TEXT 'Aus-dem-Messenger' -n {PK}/.MainActivity"); time.sleep(2); say('Geteilter Text im Eintrag',c.js("D&&D.text")=='Aus-dem-Messenger',c.js("D&&D.text")); c.js("closeAll();S.draft=null;N.saveDraft('{}');render()")
@step('Schnellzugriffe')
def _():
    start('-a app.mitschrift.TASK'); say('Kurzbefehl Aufgabe',c.js("D&&D.type")=='aufgabe'); c.js("closeAll()"); adb(f'cmd statusbar add-tile {PK}/.QuickTile'); time.sleep(1); adb('input keyevent 3'); time.sleep(1); adb('cmd statusbar expand-settings'); time.sleep(2); shot('08_kachel'); adb(f'cmd statusbar click-tile {PK}/.QuickTile'); time.sleep(3); shot('09_nach_kachel'); say('Kachel öffnet Eintrag',c.js("!!W")); c.js("closeAll()"); adb('cmd statusbar collapse')
@step('Foto aus der Galerie')
def _():
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(1600,1200),(170,190,205)); d=ImageDraw.Draw(im); d.rectangle((300,200,1300,1000),fill='white'); [d.rectangle((380,300+i*70,1100-(i*97)%300,325+i*70),fill=(60,70,90)) for i in range(9)]; im.save('/tmp/t.jpg'); sh('adb push /tmp/t.jpg /sdcard/Pictures/zettel.jpg'); adb('am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d file:///sdcard/Pictures/zettel.jpg'); adb('content call --uri content://media --method scan_volume --arg external_primary'); time.sleep(3)
    c.js("A.new()"); time.sleep(.5); c.js("$('#txt').value='Zettel am Brett';$('#txt').dispatchEvent(new Event('input',{bubbles:true}));N.pick('images')"); time.sleep(4); shot('10_galerie'); 
    if not tapui(r'(Photo|Foto|Media).*(taken|aufgenommen|on |am |vom |\d)|icon_thumbnail',12): shot('10b')
    time.sleep(1); shot('10c'); tapui(r'^(Add|Hinzufügen|Done|Fertig|Select|Auswählen)\b|button_add',6); time.sleep(4); shot('11_foto_im_eintrag'); say('Foto verschlüsselt übernommen',c.js("!!D&&D.att.length===1&&D.att[0].img&&D.att[0].w===1600"),c.js("JSON.stringify(D&&D.att)"))
    if c.js("!!D&&D.att.length===1"): c.click('[data-a=wsave]'); say('Vorschau lesbar',c.js("N.att(live().find(e=>e.cur.att).cur.att[0].id+'.p').length>5000")); c.js("A.photo((e=>e.id+'|'+e.cur.att[0].id)(live().find(e=>e.cur.att)))"); time.sleep(1); shot('12_foto_gross'); c.js("closeAll()")
@step('Kamera')
def _():
    c.js("closeAll();S.draft=null;A.new()"); time.sleep(.5); c.js("$('#txt').value='Kamera';$('#txt').dispatchEvent(new Event('input',{bubbles:true}));N.pick('camera')"); time.sleep(6)
    for _ in range(4):
        if not tapui(r'^(While using|Während|NEXT|WEITER|Allow|Zulassen|Got it|OK)\b|allow_foreground',2): break
    shot('13_kamera'); adb('input keyevent 27'); time.sleep(4); shot('13b_kamera'); tapui(r'done_button|^\|?(Done|Fertig|OK)|(Done|Fertig)',8); time.sleep(5); shot('14_nach_kamera'); say('Kamerafoto übernommen',c.js("!!D&&D.att.length===1&&D.att[0].img"),c.js("JSON.stringify([!!D,D&&D.att])")); c.js("closeAll();S.draft=null;N.saveDraft('{}');render()")
    start()
@step('PDF speichern')
def _():
    c.js("closeAll();report();rgo('save');1"); time.sleep(6); shot('15_pdf_speichern'); say('Speichern-Dialog',tapui(r'^(SAVE|Save|SPEICHERN|Speichern)\|',10)); time.sleep(3); f=adb('ls /sdcard/Download/ /sdcard/Documents/ 2>/dev/null'); say('PDF im Ordner','.pdf' in f,f); sh(f'adb exec-out "cat /sdcard/Download/*.pdf" > {O}/bericht.pdf'); say('PDF gültig',open(f'{O}/bericht.pdf','rb').read(5)==b'%PDF-'); shot('16_nach_pdf'); c.js("closeAll()")
@step('Backup und Einspielen')
def _():
    n=c.js("live().length"); c.js("A.backup()"); time.sleep(.5); c.js("$('#pw1').value='geheim123';$('#pw2').value='geheim123'"); c.click('#pwb'); time.sleep(4); shot('17_backup'); tapui(r'^(SAVE|Save|SPEICHERN|Speichern)\|',10); time.sleep(6); shot('18_backup_fertig'); f=adb('ls -la /sdcard/Download/'); say('Backup-Datei da','.msb' in f,f); say('Backup vermerkt',c.js("S.set.backupAt>0"))
    c.js("put('entry',uid('e'),'create',{type:'notiz',at:Date.now(),text:'Nach dem Backup'});refresh()"); say('Einer mehr',c.js("live().length")==n+1); c.js("A.restore()"); time.sleep(4); shot('19_waehlen'); tapui(r'^Mitschrift-Backup',12); time.sleep(3); c.js("$('#pw1').value='falsch'"); c.click('#pwb'); time.sleep(4); say('Falsches Passwort erkannt',c.js("$('#pwe').textContent")=='Das Passwort stimmt nicht.',c.js("$('#pwe')&&$('#pwe').textContent")); say('Daten unverändert',c.js("live().length")==n+1); c.js("$('#pw1').value='geheim123'"); c.click('#pwb'); time.sleep(5); shot('20_eingespielt'); say('Backup eingespielt',c.js("live().length")==n,str(c.js("live().length"))); say('Foto nach Einspielen',c.js("(e=>!e||N.att(e.cur.att[0].id+'.p').length>5000)(live().find(e=>e.cur.att))"))
@step('Erinnerung')
def _():
    adb(f'pm grant {PK} android.permission.POST_NOTIFICATIONS'); c.js("put('entry',uid('e'),'create',{type:'aufgabe',at:Date.now(),text:'',todos:[{id:uid('t'),t:'Schluessel zurueckgeben',due:Date.now()+45000}]});remind();refresh()"); a=adb(f'dumpsys alarm | grep -c {PK}'); say('Wecker gestellt',int(a or 0)>0,a); adb('input keyevent 3')
    # Neustart nachstellen: Prozess weg, Wecker ueber Boot-Signal neu
    adb('am kill '+PK); time.sleep(50); d=adb(f'dumpsys notification --noredact | grep -A25 "pkg={PK}" | grep -E "android.title|android.text"'); say('Benachrichtigung kommt','Schluessel' in d,d[:300]); adb('cmd statusbar expand-notifications'); time.sleep(2); shot('21_erinnerung'); adb('cmd statusbar collapse'); start(); c.on()
    r=adb(f'am broadcast -a android.intent.action.BOOT_COMPLETED -n {PK}/.ReminderReceiver'); say('Neustart-Signal verarbeitet','result=0' in r,r)
@step('Widget')
def _():
    c.js("closeAll();N.pinWidget()"); time.sleep(3); shot('27_widget_frage'); say('Widget-Frage',tapui(r'^(Add to home|Add automatically|Zum Startbildschirm|Add|Hinzufügen)',8)); adb('input keyevent 3'); time.sleep(3); shot('28_widget'); say('Widget öffnet Eintrag',tapui(r'^Notieren\|',6)); time.sleep(3); say('Eintrag offen',c.js("!!W")); c.js("closeAll()")
@step('Diktat')
def _():
    adb(f'pm grant {PK} android.permission.RECORD_AUDIO'); c.js("closeAll();S.draft=null;A.dictate()"); time.sleep(4); shot('22_diktat'); say('Diktat startet oder erklärt sich',c.js("!!rec||!!$('.sheet')")); c.js("N.speech('stop');closeAll();S.draft=null;N.saveDraft('{}')"); say('App lebt',c.js("S.ready"))
@step('Sperre')
def _():
    print(adb('locksettings set-pin 1234')); adb('am force-stop '+PK); start(); time.sleep(2); shot('23_gesperrt'); c.on(); say('Gesperrt, keine Daten geladen',c.js("!S.ready&&S.ent.size===0&&N.load()==='LOCKED'")); say('Schreiben gesperrt',c.js("N.put('entry','x','create','{}')").startswith('ERR')); adb('input text 1234'); adb('input keyevent 66'); time.sleep(3); say('Entsperrt nach 3 s',c.js("S.ready")); time.sleep(4); shot('24_entsperrt'); say('Entsperrt mit PIN',c.js("S.ready&&live().length>0"))
    c.js("S.set.lockAfter=0;setts();A.settings()"); time.sleep(1); adb('input keyevent 3'); time.sleep(5); start(); time.sleep(1); shot('25_wieder_gesperrt'); say('Nach Verlassen wieder gesperrt',c.js("!S.ready&&$('#over').innerHTML===''")); adb('input text 1234'); adb('input keyevent 66'); time.sleep(3); say('Wieder offen',c.js("S.ready"))
    c.js("S.set.secure=true;setts()"); time.sleep(1); say('Screenshot-Sperre','SECURE' in adb(f'dumpsys window windows | grep -A30 "{PK}/{PK}.MainActivity" | grep -E "fl=|flags="')); c.js("S.set.secure=false;S.set.lockAfter=60;setts()")
@step('Echte Fassung')
def _():
    n=c.js("live().length"); print(sh('adb install -r Mitschrift.apk',120)); start(); time.sleep(1); shot('26a'); time.sleep(3); adb('input text 1234'); adb('input keyevent 66'); time.sleep(3); shot('26b'); time.sleep(6); shot('26c'); adb('input keyevent 3'); time.sleep(1); start(); time.sleep(2); shot('26d'); r=adb(f'pidof {PK}'); say('Echte APK läuft über den Daten der alten',bool(r)); l=sh('adb shell cat /proc/net/unix | grep webview_devtools_remote_'+r.split()[0]) if r else 'x'; say('Ohne Fernzugriff',l=='',l)
lc=sh('adb logcat -d -v brief',60); open(f'{O}/logcat.txt','w').write('\n'.join(x for x in lc.split('\n') if re.search(r'Mitschrift|AndroidRuntime|app\.mitschrift',x))[-60000:])
say('Kein Absturz',not re.search(r'FATAL EXCEPTION[\s\S]{0,400}app\.mitschrift',lc)); je=[x for x in lc.split('\n') if 'Mitschrift' in x and re.search(r'js: .*(Error|Refused|Uncaught)',x)]; say('Keine Skriptfehler',not je,' | '.join(je)[:600])
open(f'{O}/ergebnis.txt','w').write('\n'.join(log))
