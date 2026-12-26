"""Ersatz-Server für den Handy-Test der Einkaufsliste, baut auf dem Ersatz des Kalenders auf."""
import importlib.util,json,hashlib,time
s=importlib.util.spec_from_file_location('kal','../kalender/ersatz.py'); K=importlib.util.module_from_spec(s); s.loader.exec_module(K)
z=K.z; now=K.now; Bad=K.Bad; an=K.an; aus=K.aus; cv=K.cv
it={}; fotos={}; st={'rev':0,'app':0}
def person(m): return dict(me=m['i'],name=m['n'],members=[dict(i=x['i'],n=x['n'],c=x.get('col',0),g=x['g']) for x in z.m],app=st['app'],time=now())
def sync(b,m):
    off=now()-b.get('now',now())
    for x in b.get('push',[]):
        o=it.setdefault(x['k'],dict(d=dict(n='',c='ei',i='',q='',p='',o=False,w=False,g=False),ts={},v=0)); at=min(now(),x['m']+off); ch=o['v']==0
        for f,v in x['d'].items():
            if at>=o['ts'].get(f,0):
                o['ts'][f]=at
                if o['d'][f]!=v:
                    o['d'][f]=v; ch=True
                    if f=='o': o['d'].update(b=m['i'],a=at,w=False)
        if ch: st['rev']+=1; o['v']=st['rev']
    s=b.get('since',0); l=sorted((o['v'],k,o['d']) for k,o in it.items() if o['v']>s)
    return dict(rev=st['rev'],more=False,items=[dict(k=k,**d) for v,k,d in l],**person(m))
class H(K.H):
    def do_GET(s):
        if not s.path.startswith('/api/einkauf/'): return super().do_GET()
        try:
            m=s.who(); w=s.path[13:]
            if w.startswith('foto/'):
                d=fotos.get(w[5:])
                if not d: raise Bad(404,'foto')
                s.send_response(200); s.send_header('content-type','image/jpeg'); s.send_header('content-length',str(len(d))); s.end_headers(); s.wfile.write(d); return
            since=int(w.split('since=')[1]); end=time.time()+25
            with cv:
                while True:
                    s.who()
                    if st['rev']>since: return s.out(200,{'change':True})
                    if time.time()>end: return s.out(200,{'change':False})
                    cv.wait(1)
        except Bad as e: s.out(e.st,{'error':e.w})
        except OSError: pass
    def do_POST(s):
        if not s.path.startswith('/api/einkauf/'): return super().do_POST()
        try:
            d=s.rfile.read(int(s.headers.get('content-length') or 0)); w=s.path[13:]
            if w=='zugang':
                k=''.join(c for c in json.loads(d)['key'].upper() if c.isalnum()); m=next((x for x in z.m if not x['g'] and x.get('k','').replace('-','')==k),None)
                if not m: raise Bad(403,'umzug')
                return s.out(200,dict(token=m['t'],**person(m)))
            m=s.who()
            if w.startswith('foto/'):
                if hashlib.sha256(d).hexdigest()!=w[5:]: raise Bad(400,'foto')
                fotos[w[5:]]=d; return s.out(200,{'ok':True})
            with cv: r=sync(json.loads(d),m); cv.notify_all()
            s.out(200,r)
        except Bad as e: s.out(e.st,{'error':e.w})
        except OSError: pass
K.H=H
