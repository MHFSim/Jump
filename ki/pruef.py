import json,sys,time,urllib.request,subprocess
D=json.load(open('ki/fragen.json')); name,m=sys.argv[1:3]
def frag(txt,schema,n):
    r=dict(messages=[{'role':'system','content':D['regel']},{'role':'user','content':txt}],temperature=0,max_tokens=n,cache_prompt=True,chat_template_kwargs={'enable_thinking':False},response_format={'type':'json_schema','json_schema':{'name':'a','schema':schema}})
    t=time.time(); q=urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions',json.dumps(r).encode(),{'Content-Type':'application/json'})
    try: a=json.load(urllib.request.urlopen(q,timeout=120))
    except Exception as e: return None,time.time()-t,str(e)+getattr(e,'read',lambda:b'')().decode()[:300]
    try: j=json.loads(a['choices'][0]['message']['content'])
    except Exception: j=None
    g=a.get('timings',{}); return j,time.time()-t,f"{g.get('prompt_n')}t {g.get('prompt_per_second',0):.0f}/s aus {g.get('predicted_n')}t {g.get('predicted_per_second',0):.0f}/s"
srv=subprocess.Popen(['./llama/llama-server','-m',m,'--port','8099','-c','3072','--cache-ram','0','-t','4','-np','1','--jinja','--no-webui'],stdout=open(f'srv_{name}.txt','w'),stderr=subprocess.STDOUT)
for _ in range(120):
    try: urllib.request.urlopen('http://127.0.0.1:8099/health',timeout=2); break
    except Exception: time.sleep(1)
for art in ('nur_nr','mit_lage'):
    ok=nah=bad=0; ts=0; fehl=[]
    for f in D['f']:
        P={'nr':{'type':'integer','minimum':0,'maximum':len(f['ids'])-1}}
        if art=='mit_lage': P={'lage':{'type':'string','maxLength':90},**P}
        j,t,mm=frag(f['frage']+('\n\nAntworte mit der Nummer des Knopfs.' if art=='nur_nr' else '\n\nBeschreibe in einem kurzen Satz, was das Spiel gerade will, und nenne dann die Nummer des Knopfs.'),{'type':'object','properties':P,'required':list(P),'additionalProperties':False},90)
        h=f['ids'][j['nr']] if j and 0<=j.get('nr',-1)<len(f['ids']) else None
        u='GUT' if h in f['gut'] else 'ok ' if h in f['auch'] else 'BÖSE' if h in f['schlecht'] else '--'
        ok+=u=='GUT'; nah+=u=='ok '; bad+=u=='BÖSE'; ts+=t
        print(f"{art} {f['n']:15} {u:5} {h} {t:4.1f}s {mm} {(j or {}).get('lage','')}",flush=True)
    print(f'== {name} {art}: gut {ok}/{len(D["f"])}, auch ok {nah}, schlimm {bad}, Schnitt {ts/len(D["f"]):.1f}s',flush=True)
print('Speicher',subprocess.run(f'grep -E "VmHWM|RssAnon" /proc/{srv.pid}/status',shell=True,capture_output=True,text=True).stdout.split()); srv.kill()
