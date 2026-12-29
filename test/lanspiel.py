import asyncio,subprocess,json,sys,threading,queue,time
from playwright.async_api import async_playwright
class Host:
    def __init__(s):
        s.p=subprocess.Popen(['java','-cp','test/out','at.boinkies.game.HostSim','index.html'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8',bufsize=1);s.q=queue.Queue();threading.Thread(target=lambda:[s.q.put(x.rstrip('\n')) for x in s.p.stdout],daemon=True).start();s.port=int(s.q.get(timeout=5).split()[1])
    def w(s,x):
        try:s.p.stdin.write(x+'\n');s.p.stdin.flush()
        except Exception:pass
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8123','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);H=Host();er={}
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox'])
            async def page(url,init,nm):
                c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=1);pg=await c.new_page();pg.on('pageerror',lambda e:er.__setitem__(nm+': '+(e.stack or str(e))[:300],1))
                await c.expose_function('pyB',lambda x:H.w(x));await pg.add_init_script(init+";try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1)}catch(e){}");await pg.goto(url);await pg.wait_for_timeout(400);await pg.fill('#name',nm);return pg
            LB="if(window===top)window.LANB={search(){},host:()=>JSON.stringify({ip:'127.0.0.1',port:%d}),ip:()=>'127.0.0.1',send(s){pyB('S '+s)},info(s){pyB('I '+s)},stop(){pyB('X')},leave(){},join(){}}"%H.port
            A=await page('http://127.0.0.1:8123/index.html',LB,'Anna');run=[True]
            async def pump():
                while run[0]:
                    ev=[]
                    while not H.q.empty():
                        x=H.q.get();k=x[0]
                        if k=='T':
                            _,c,t=x.split(' ',2);ev.append(['t',int(c),t])
                        elif k=='L':ev.append(['l',int(x[2:])])
                    if ev:
                        try:await A.evaluate("e=>lanEv(e)",ev)
                        except Exception as e:print('pump',str(e)[:100])
                    await asyncio.sleep(.012)
            pt=asyncio.create_task(pump())
            await A.evaluate("setGame(2);setMode(71);botF=true;botN=2;0");await A.wait_for_timeout(1600);await A.tap('#fr');await A.wait_for_timeout(400);await A.tap('#hostGo');await A.wait_for_timeout(1500);await A.tap('#ivX')
            U=f'http://127.0.0.1:{H.port}/';B=await page(U,'','Bert');C=await page(U,'','Cleo');await B.wait_for_timeout(2200);await B.screenshot(path='test/l_gast.png')
            print('Gast sieht:',(await B.inner_text('#servers')).replace('\n',' | '))
            for g in(B,C):await g.tap('.sv')
            await A.wait_for_timeout(2500);q="[Net.kind,mode,RUN,waitGo,round,Net.sd,me.x|0,me.y|0,[...others.values()].filter(o=>o.in).map(o=>o.name+':'+Math.round((MIX?o.mp:RUN?o.rx:o.ry)/10)).sort().join(' ')].join(' ')"
            async def st(t):
                print('--',t)
                for n,g in(('A',A),('B',B),('C',C)):print('  ',n,await g.evaluate(q))
            await st('Warteraum');await A.screenshot(path='test/l_warte.png');await B.screenshot(path='test/l_warteB.png')
            await A.tap('#startBtn',force=True);await A.wait_for_timeout(5300)
            for g in(A,B,C):await g.evaluate("window.fz=setInterval(()=>{if(playing&&!paused()){if(RUN&&Math.random()<.12)runJump();inputX=[-1,0,1][Math.random()*3|0];if(Math.random()<.05)act('item');if(Math.random()<.05)act('punch')}},100)")
            await A.wait_for_timeout(9000);await st('Rennen läuft')
            u=await asyncio.gather(*[g.evaluate("(()=>{const o={};for(const p of [me,...others.values()])o[p.name]=[Math.round(p===me?me.x:p.rx),Math.round(p===me?me.y:p.ry)];return o})()") for g in(A,B,C)])
            print('   gleiche Stelle auf allen Handys:',{k:[x.get(k) for x in u] for k in u[0]})
            # Verbindung von B kurz weg
            await B.evaluate("Net.ws.close()");await B.wait_for_timeout(2500);await st('B kurz getrennt, wieder da')
            # Gastgeber wechselt das Spiel, alle kommen mit
            await A.evaluate("leaveGame()");await A.wait_for_timeout(600);print('Knöpfe Gastgeber:',(await A.inner_text('#goRow')).replace('\n',' '),'|',await A.inner_text('#lobby'));await A.evaluate("setGame(0);setMode(5000)");await A.wait_for_timeout(500);print('   ',await A.inner_text('#go'));await A.screenshot(path='test/l_mit.png');await A.tap('#go');await A.wait_for_timeout(1500);await st('neues Spiel HÜPF! 5000 m')
            await A.tap('#startBtn',force=True);await A.wait_for_timeout(9000);await st('läuft')
            await C.evaluate("leaveGame()");await A.wait_for_timeout(800);print('C geht. A sieht',await A.evaluate("others.size+' '+Net.conns.size"));
            await A.evaluate("Net.close();leaveGame()");await A.wait_for_timeout(900);print('Gastgeber schließt. B:',await B.evaluate("[playing,Net.kind,$('#toast').textContent].join('|')"))
            print('FEHLER:',er or 'keine');run[0]=False;await pt;await b.close()
    finally:srv.kill();H.p.kill()
asyncio.run(main())
