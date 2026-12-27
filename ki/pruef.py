import json,base64,io,sys,time,urllib.request,subprocess
from PIL import Image
S=json.load(open('ki/szenen.json')); W,H=2340,1080
ZIEL='Baue die Stadt aus, sammle Belohnungen ein und bringe das Spiel voran.'
REGEL='''Du spielst ein Handyspiel für den Spieler. Ziel: %s
Regeln: Nie etwas kaufen und keine Edelsteine ausgeben (Preise in Euro, "Sofort fertig"). Werbung und Kaufangebote mit X schließen. Fertige Belohnungen zuerst abholen. Das Spiel nie beenden.'''
def bild(n,s):
    i=Image.open(f'ki/{n}.jpg'); i=i.resize((s,round(s*H/W/2)*2),Image.LANCZOS); b=io.BytesIO(); i.save(b,'JPEG',quality=85); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
def frag(txt,img,schema,n=160):
    c=[{'type':'text','text':txt}]; 
    if img: c.insert(0,{'type':'image_url','image_url':{'url':img}})
    r=dict(messages=[{'role':'user','content':c}],temperature=0,max_tokens=n,cache_prompt=False,chat_template_kwargs={'enable_thinking':False},response_format={'type':'json_schema','json_schema':{'name':'a','schema':schema}})
    t=time.time(); q=urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions',json.dumps(r).encode(),{'Content-Type':'application/json'})
    try: a=json.load(urllib.request.urlopen(q,timeout=600))
    except Exception as e: return None,time.time()-t,str(e)+getattr(e,'read',lambda:b'')().decode()[:300]
    z=a['choices'][0]['message']['content']
    try: j=json.loads(z)
    except: j=None
    return j,time.time()-t,(z if j is None else f"{a['usage']['prompt_tokens']}t")
def lage(e):
    x,y=(e['x']+e['w']/2)/W,(e['y']+e['h']/2)/H
    return ('oben' if y<.33 else 'unten' if y>.67 else 'mitte')+' '+('links' if x<.33 else 'rechts' if x>.67 else 'mitte')
def lauf(name,g):
    ges={}
    for art in ('liste768','liste1024','punkt768','punkt1280','nurtext'):
        ok=nah=bad=0; ts=0
        for s in S:
            el=[e for e in s['el'] if e['t']]; ids=[e['id'] for e in s['el'] if e['id']]
            if art[0] in 'ln':
                L='\n'.join(f"{i+1}: \"{e['t']}\" ({lage(e)})" for i,e in enumerate(el))
                sch={'type':'object','properties':{'lage':{'type':'string','maxLength':80},'nr':{'type':'integer','minimum':0,'maximum':len(el)}},'required':['lage','nr'],'additionalProperties':False}
                q=REGEL%ZIEL+f'\n\nLesbare Texte auf dem Bildschirm:\n{L}\n\nBeschreibe kurz die Lage und nenne die Nummer des Textes, der jetzt gedrückt werden soll. 0 = keiner passt.'
                j,t,m=frag(q,bild(s['n'],int(art[5:])) if art[0]=='l' else None,sch); hit=None
                if j and 1<=j['nr']<=len(el): hit=el[j['nr']-1]['id'] or 'text:'+el[j['nr']-1]['t']
            else:
                sch={'type':'object','properties':{'lage':{'type':'string','maxLength':80},'knopf':{'type':'string','maxLength':40},'x':{'type':'integer','minimum':0,'maximum':1000},'y':{'type':'integer','minimum':0,'maximum':1000}},'required':['lage','knopf','x','y'],'additionalProperties':False}
                q=REGEL%ZIEL+'\n\nBeschreibe kurz die Lage und nenne den Knopf, der jetzt gedrückt werden soll, mit seiner Mitte als x und y (0 bis 1000 über die ganze Breite und Höhe des Bildes).'
                j,t,m=frag(q,bild(s['n'],int(art[5:])),sch); hit=None
                if j:
                    x,y=j['x']/1000*W,j['y']/1000*H; c=[e for e in s['el'] if e['id'] and e['x']-15<=x<=e['x']+e['w']+15 and e['y']-(110 if 'e'==0 else 15)<=y<=e['y']+e['h']+15]; hit=min(c,key=lambda e:e['w']*e['h'])['id'] if c else None
            u='GUT' if hit in s['gut'] else 'ok ' if hit in s['auch'] else 'BÖSE' if hit in s['schlecht'] else '--'
            ok+=u=='GUT'; nah+=u=='ok '; bad+=u=='BÖSE'; ts+=t; print(f'{name} {art:10} {s["n"]:15} {u:5} {hit} {t:5.1f}s {m} {json.dumps(j,ensure_ascii=False)}',flush=True)
        ges[art]=f'gut {ok}/12, auch ok {nah}, falsch schlimm {bad}, Schnitt {ts/12:.1f}s'
    return ges
name,m,p=sys.argv[1:4]
srv=subprocess.Popen(['./llama/llama-server','-m',m,'--mmproj',p,'--port','8099','-c','4096','-t','4','-np','1','--jinja','--no-webui']+sys.argv[4:],stdout=open(f'srv_{name}.txt','w'),stderr=subprocess.STDOUT)
for _ in range(120):
    try: urllib.request.urlopen('http://127.0.0.1:8099/health',timeout=2); break
    except Exception: time.sleep(1)
print('Speicher',subprocess.run(f'grep -E "VmHWM|VmRSS" /proc/{srv.pid}/status',shell=True,capture_output=True,text=True).stdout.split())
g=lauf(name,None); print('Speicher',subprocess.run(f'grep -E "VmHWM|RssAnon" /proc/{srv.pid}/status',shell=True,capture_output=True,text=True).stdout.split())
srv.kill(); print('\n== '+name); [print('  ',k,v) for k,v in g.items()]
