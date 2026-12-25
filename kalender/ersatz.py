"""Ersatz-Server nur für den Handy-Test: hält alles im Speicher."""
import json,time,threading,uuid,http.server
class Z:
    pass
z=Z(); z.m=[]; z.e={}; z.rev=0; z.info=0; z.code='1357'; z.app=0; z.fail=0; cv=threading.Condition(threading.RLock())
class Bad(Exception):
    def __init__(s,st,w): s.st=st; s.w=w
now=lambda:int(time.time()*1000)
def nr(): z.rev+=1; return z.rev
def about(m):
    o=next((x for x in z.m if x['o'] and not x['g']),None)
    return dict(me=m['i'],name=m['n'],owner=m['o'],members=[dict(i=x['i'],n=x['n'],c=x.get('col',0),o=x['o'],g=x['g']) for x in z.m],plan=o['d'] if o and o['s'] else '',mine=m['d'],share=m['s'],code=z.code if m['o'] else '',app=z.app,time=now())
def latest(m): return max([z.info]+[e['v'] for e in z.e.values() if e['c'] in (0,m['i'])])
def frei(n,i=0):
    if any(x['n'].lower()==n.lower() and not x['g'] and x['i']!=i for x in z.m): raise Bad(409,'vergeben')
def neu(m): m['t']=uuid.uuid4().hex*2; m['k']='-'.join(uuid.uuid4().hex[:4].upper() for _ in range(3)); return dict(token=m['t'],key=m['k'],**about(m))
def join(b):
    if b.get('code')!=z.code: raise Bad(403,'code')
    n=' '.join(b['name'].split())[:24]; alt=next((x for x in z.m if x.get('at') and x['at']==b.get('attempt') and not x['g']),None)
    if alt: return neu(alt)
    frei(n); m=dict(i=len(z.m)+1,n=n,o=not any(x['o'] and not x['g'] for x in z.m),g=False,d='',s=True,at=b.get('attempt')); z.m.append(m); z.info=nr(); return neu(m)
def move(b):
    k=''.join(c for c in b['key'].upper() if c.isalnum())
    for m in z.m:
        if not m['g'] and m['k'].replace('-','')==k: return neu(m)
    raise Bad(403,'umzug')
def sync(b,m):
    since=b.get('since',0); off=now()-b.get('now',now()); ack=[]
    for p in b.get('push',[]):
        o=z.e.get(p['u']); at=min(now(),p['m']+off)
        if o and o['c'] not in (0,m['i']): ack.append(dict(u=p['u'],x=1)); continue
        if not o and p.get('g'): ack.append(dict(u=p['u'],v=0)); continue
        if o and o['v']>p['v'] and o['up']>at: ack.append(dict(u=p['u'],v=o['v'],x=1,**({'g':1} if o['g'] else {}))); continue
        v=nr()
        if p.get('g'): o.update(g=True,d={},v=v,up=at,ed=m['i']); ack.append(dict(u=p['u'],v=v)); continue
        if o: o.update(g=False,d=p['d'],k=p['k'],v=v,up=at,ed=m['i'])
        else: o=z.e[p['u']]=dict(c=0 if p['c']=='s' else m['i'],k=p['k'],d=p['d'],g=False,v=v,up=at,cr=at,by=m['i'],ed=m['i'])
        ack.append(dict(u=p['u'],v=v,b=o['by'],c=o['cr']))
    if 'dienst' in b: m['d']=b['dienst']; m['s']=b.get('share',True); z.info=nr()
    l=sorted(((u,e) for u,e in z.e.items() if e['c'] in (0,m['i']) and e['v']>since and (since>0 or not e['g'])),key=lambda x:x[1]['v'])
    return dict(rev=latest(m),more=False,ack=ack,items=[dict(u=u,g=1,v=e['v']) if e['g'] else dict(u=u,c='p' if e['c'] else 's',k=e['k'],d=e['d'],b=e['by'],e=e['ed'],t=e['cr'],v=e['v']) for u,e in l],**about(m))
def name(b,m): frei(b['name'],m['i']); m['n']=b['name']; z.info=nr(); return about(m)
def color(b,m): m['col']=b['color']; z.info=nr(); return about(m)
def key(b,m): neu(m); return dict(key=m['k'])
def remove(b,m):
    if not m['o']: raise Bad(403,'recht')
    z.m[b['id']-1]['g']=True; z.info=nr(); return about(m)
def code(b,m): z.code=b['code']; return about(m)
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def handle_one_request(s):
        if tot: s.close_connection=True; return
        super().handle_one_request()
        if tot: s.close_connection=True
    def out(s,st,o):
        if tot: s.close_connection=True; return
        t=json.dumps(o).encode(); s.send_response(st); s.send_header('content-type','application/json'); s.send_header('content-length',str(len(t))); s.end_headers(); s.wfile.write(t)
    def who(s):
        t=(s.headers.get('authorization') or '')[7:]; m=next((x for x in z.m if x.get('t')==t and not x['g']),None)
        if not m: raise Bad(410,'abgemeldet')
        return m
    def do_GET(s):
        try:
            if s.path=='/health': return s.out(200,{'ok':True})
            since=int(s.path.split('since=')[1]); end=time.time()+25
            with cv:
                while True:
                    m=s.who()
                    if latest(m)>since: return s.out(200,{'change':True})
                    if time.time()>end: return s.out(200,{'change':False})
                    cv.wait(1)
        except Bad as e: s.out(e.st,{'error':e.w})
        except OSError: pass
    def do_POST(s):
        try:
            b=json.loads(s.rfile.read(int(s.headers.get('content-length') or 0))); n=s.path[5:]
            with cv:
                r={'join':join,'move':move}[n](b) if n in('join','move') else {'sync':sync,'name':name,'color':color,'key':key,'remove':remove,'code':code}[n](b,s.who()); cv.notify_all()
            s.out(200,r)
        except Bad as e: s.out(e.st,{'error':e.w})
        except OSError: pass
srv=None; tot=False
class S(http.server.ThreadingHTTPServer): daemon_threads=True; allow_reuse_address=True
def an(port=4555):
    global srv,tot
    tot=False; srv=S(('0.0.0.0',port),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
def aus():
    global tot
    tot=True; srv.shutdown(); srv.server_close()
