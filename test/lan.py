import subprocess,threading,json,time,socket,http.client
h=subprocess.Popen(['java','-cp','test/out','at.letsjump.game.HostSim','src.html'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8')
L=[];t=threading.Thread(target=lambda:[L.append(x.rstrip('\n')) for x in h.stdout],daemon=True);t.start()
try:
    time.sleep(1);print(L[0]);ip='127.0.0.1';port=L[0].split()[1]
    def w(s):h.stdin.write(s+'\n');h.stdin.flush()
    w('I {"n":"Anna"}')
    u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);u.settimeout(2);u.sendto(b'LETSJUMP?1',(ip,47790));print('Suchruf:',u.recv(999));u.sendto(b'quatsch',(ip,47790));u.settimeout(.5)
    try:print('FALSCH',u.recv(99))
    except socket.timeout:print('Unsinn wird ignoriert')
    c=subprocess.Popen(['java','-cp','test/out','at.letsjump.game.ClientSim',ip,port],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True);time.sleep(1.5)
    for i in range(200):w('S {"x":%d,"s":"Übung"}'%i)
    print(c.communicate(timeout=20)[0]);T=[x for x in L if x.startswith('T ')]
    print('Server bekam',len(T),'letzte',T[-1] if T else None,'geordnet',[json.loads(x.split(' ',2)[2])['n'] for x in T]==list(range(len(T))),[x for x in L if x[0] in 'JL'])
    def g(p,hd={}):
        k=http.client.HTTPConnection(ip,int(port),timeout=5);k.request('GET',p,headers=hd);r=k.getresponse();return r.status,len(r.read())
    print('Seite',g('/?bot=1'),'info',g('/info'),'fremde Seite',g('/ws',{'Sec-WebSocket-Key':'x','Origin':'http://boese.example'}),'fremder Pfad',g('/../../etc/passwd'))
    w('Q');h.wait(5)
finally:h.kill()
