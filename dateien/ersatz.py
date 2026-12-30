"""Einfacher Ersatz-Server für den Test: ein Ordner im Speicher des Rechners"""
import http.server,json,os,threading,base64,shutil
R='/tmp/ersatz'; os.makedirs(R,exist_ok=True); TOK='a'*64; CODE='ABCD2345'; LOG=[]; V=1; USB=True
ORTE=[('Ablage','ablage','c'),('Desktop','desktop','c'),('Dokumente','dokumente','c'),('Downloads','downloads','c'),('Bilder','bilder','c'),('Musik','musik','c'),('Videos','videos','c'),('Mein Stick (E)','usb','e')]
def pfad(p):
    import sys; m=sys.modules[__name__]
    if m.V<2: return os.path.join(R,p)
    k,_,r=p.partition('/'); return os.path.join(R,r) if k=='Ablage' else os.path.join('/tmp/orte',p)
def z(n,p): s=os.lstat(p); d=os.path.isdir(p); return [n,int(d),0 if d else s.st_size,int(s.st_mtime*1000),"","",1766660400000]
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def out(s,c,b,h={}):
        b=b if isinstance(b,bytes) else json.dumps(b).encode(); s.send_response(c); [s.send_header(k,str(v)) for k,v in h.items()]; s.send_header('content-length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def pf(s): return pfad(base64.urlsafe_b64decode(s.headers.get('X-Pfad','')).decode())
    def do_GET(s):
        if s.headers.get('authorization')!='Bearer '+TOK: return s.out(401,{'fehler':'x'})
        p=s.pf(); LOG.append(('get',p,s.headers.get('Range')))
        if not os.path.isfile(p): return s.out(404,{'fehler':'weg'})
        d=open(p,'rb').read(); n=len(d); r=s.headers.get('Range')
        if r: a,b=r[6:].split('-'); a=int(a); b=int(b) if b else n-1; return s.out(206,d[a:b+1],{'x-groesse':n}) if a<n else s.out(416,b'',{'x-groesse':n})
        s.out(200,d,{'x-groesse':n})
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length') or 0)); w=s.path[5:]
        if w=='join': return s.out(200,{'token':TOK}) if json.loads(b)['code']==CODE else s.out(403,{'fehler':'Der Code stimmt nicht'})
        if s.headers.get('authorization')!='Bearer '+TOK: return s.out(401,{'fehler':'x'})
        if w=='put':
            p=s.pf(); a=int(s.headers['X-Ab'])
            with open(p,'ab' if s.headers.get('X-Neu') else 'r+b') as f: f.seek(a); f.write(b)
            return s.out(200,{})
        o=json.loads(b); p=pfad(o.get('p','')); LOG.append((w,o))
        try:
            import sys; m=sys.modules[__name__]
            if w=='list' and m.V>1 and not o['p']: return s.out(200,{'v':2,'l':[[n,1,0,0,a,g] for n,a,g in ORTE if a!='usb' or m.USB]})
            if m.V>1 and o.get('p','').startswith('Mein') and not m.USB: return s.out(404,{'fehler':'gibt es nicht mehr'})
            if w=='list': return s.out(200,{'l':[z(n,os.path.join(p,n)) for n in os.listdir(p)]})
            if w=='stat': return s.out(200,{'n':z(os.path.basename(p),p)} if os.path.lexists(p) else {})
            if w=='mkdir': os.mkdir(p)
            if w=='move':
                q=pfad(o['b'])
                if o['p'].startswith('Mein')!=o['b'].startswith('Mein'): return s.out(409,{'fehler':'Verschieben ist hier nicht möglich'})
                if os.path.exists(q): return s.out(409,{'fehler':'gibt es schon'})
                os.rename(p,q)
            if w=='delete': os.rmdir(p) if os.path.isdir(p) else os.unlink(p)
            if w=='time': os.utime(p,(o['t']/1000,)*2)
            if w=='space': d=shutil.disk_usage(R); return s.out(200,{'frei':d.free,'gesamt':d.total})
            s.out(200,{})
        except FileNotFoundError: s.out(404,{'fehler':'weg'})
        except OSError: s.out(409,{'fehler':'geht nicht'})
def orte(): [os.makedirs('/tmp/orte/'+n,exist_ok=True) for n,_,_ in ORTE]
def an(): threading.Thread(target=http.server.ThreadingHTTPServer(('0.0.0.0',4556),H).serve_forever,daemon=True).start()
