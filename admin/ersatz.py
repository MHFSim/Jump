"""Neutraler Ersatz-Admin-Server nur für den Emulator-Test (keine echten Adressen/Namen)."""
import http.server,json,threading,os
TOK='a'*64; CODE='ABCD2345'; LOG=[]; STATE={'webserver':True,'db':True,'spiel':True,'cache':True,'tunnel':True}
def dienste():
    return [{'id':'webserver','name':'Webserver','art':'task','url':'http://example.test','up':STATE['webserver']},
            {'id':'spiel','name':'Spielserver','art':'docker','url':'http://example.test','up':STATE['spiel']},
            {'id':'db','name':'Datenbank','art':'docker','url':None,'up':STATE['db']},
            {'id':'cache','name':'Cache','art':'docker','url':None,'up':STATE['cache']},
            {'id':'admin','name':'Admin','art':'self','url':None,'up':True},
            {'id':'tunnel','name':'Tunnel','art':'tunnel','up':STATE['tunnel']}]
def status():
    return {'dienste':dienste(),'docker':True,'cpu':23,'ramUsed':12*10**9,'ramTotal':32*10**9,'uptime':183600000,
            'disks':[{'name':'C:','free':88*10**9,'size':500*10**9},{'name':'D:','free':12*10**9,'size':1000*10**9}]}
def docker():
    return {'container':[{'name':'spiel','image':'spiel:1','state':'running','status':'Up 3 hours','cpu':'2.5%','mem':'120MiB'},
                         {'name':'db','image':'db:1','state':'running','status':'Up 2 days','cpu':'0.4%','mem':'300MiB'},
                         {'name':'cache','image':'cache:1','state':'exited','status':'Exited (0) 1 hour ago'}]}
class H(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a): pass
    def out(s,c,b): b=json.dumps(b).encode(); s.send_response(c); s.send_header('content-length',str(len(b))); s.send_header('content-type','application/json'); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.path=='/health': return s.out(200,{'ok':True})
        s.out(404,{'fehler':''})
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length') or 0)); o=json.loads(b or '{}'); w=s.path[5:]
        if w=='join': return s.out(200,{'token':TOK}) if o.get('code')==CODE else s.out(403,{'fehler':'Code stimmt nicht'})
        if s.headers.get('authorization')!='Bearer '+TOK: return s.out(401,{'fehler':'abgemeldet'})
        LOG.append((w,o))
        if w in ('status','usage'): return s.out(200,status())
        if w=='docker': return s.out(200,docker())
        if w=='docker-do': return s.out(200,{'ok':True})
        if w=='restart': return s.out(200,{'ok':True})
        if w=='logs': return s.out(200,{'text':'\n'.join('Zeile %d Protokoll fuer %s'%(i,o.get('name')) for i in range(1,30))})
        if w=='power':
            if o.get('confirm')!=True: return s.out(400,{'fehler':'Bestätigung fehlt'})
            open('/tmp/power.log','a').write(o.get('action','')+'\n'); return s.out(200,{'ok':True,'msg':'PC startet in 20 Sekunden neu' if o.get('action')=='reboot' else 'PC fährt herunter'})
        s.out(404,{'fehler':''})
def an(): threading.Thread(target=http.server.ThreadingHTTPServer(('0.0.0.0',4556),H).serve_forever,daemon=True).start()
