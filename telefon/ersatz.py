"""Ersatz-Server mit erfundenen Firmen und Nummern"""
import threading,json,urllib.parse
from http.server import *
anfragen=[]; pb={'frei':False,'laeuft':0}
def z(name,phone,art='',shop='',health='',str_='Mustergasse',nr='5',plz='1090',ort='Wien',office=''):
    return '\t'.join([name,'',phone,'','','',art,shop,office,health,'','','',str_,nr,plz,ort])
def firmen(land):
    if land!=9: return [z(f'Testfirma {land}-{n}',f'+43 5555 {land}{n:04d}',shop='bakery',plz='7000',ort='Musterdorf') for n in range(80)]
    return [z('Ordination Dr. Beispiel','+43 1 5550178',health='doctor'),z('Bäckerei Musterkorn','01/555 0123; +43 1 5550124',shop='bakery',str_='Kornweg',nr='2',plz='1100'),z('Krankenhaus Musterstadt','+43 1 55540-0','hospital',str_='Amtsplatz',nr='1'),z('Paketdienst Blitz','+43 800 555019',office='company')]+[z(f'Muster {n}',f'+43 1 777{n:04d}',shop='clothes') for n in range(3000)]
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,b,t='application/json',c=200): b=b.encode(); s.send_response(c); s.send_header('content-type',t); s.send_header('content-length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length',0))).decode(); anfragen.append((s.path,b[:3000]))
        if s.path=='/api/interpreter':
            q=urllib.parse.parse_qs(b)['data'][0]; land=int(q.split('AT-')[1].split('"')[0]); return s.out('\n'.join(firmen(land))+'\n','text/csv')
        if s.path=='/pb/link/start': return s.out(json.dumps({'deviceCode':'geheim','userCode':'WXYZ-1234','verifyUrl':'https://phoneblock.net/x','interval':1,'expiresIn':600}))
        if s.path=='/pb/link/poll': pb['laeuft']+=1; return s.out(json.dumps({'status':'approved','token':'tok'} if pb['frei'] else {'status':'pending'}))
        s.out('{}',c=404)
    def do_GET(s):
        anfragen.append((s.path,s.headers.get('authorization','')))
        if s.path.startswith('/pb/blocklist'): return s.out(json.dumps({'numbers':[{'phone':'+43720555142','rating':'E_ADVERTISING','votes':40},{'phone':'+43720555143','rating':'G_FRAUD','votes':90},{'phone':'+43720555144','rating':'B_MISSED','votes':1}],'version':7}))
        s.out('{}',c=404)
threading.Thread(target=ThreadingHTTPServer(('0.0.0.0',4555),H).serve_forever,daemon=True).start()
