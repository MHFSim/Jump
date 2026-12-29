"""Zwei Handys im selben Raum: Treffer am Endgegner müssen bei beiden zählen. Dazu: Datei direkt geöffnet (file:)."""
import asyncio
exec(open('test/lanspiel.py').read().split('async def main')[0])
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8123','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);H=Host();er={}
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            async def page(url,init,nm):
                c=await b.new_context(viewport={'width':300,'height':650},has_touch=True,device_scale_factor=1);pg=await c.new_page();pg.on('pageerror',lambda e:er.__setitem__(nm+': '+(e.stack or str(e))[:300],1))
                await c.expose_function('pyB',lambda x:H.w(x));await pg.add_init_script(init+";try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1)}catch(e){}");await pg.goto(url);await pg.wait_for_timeout(900);await pg.fill('#name',nm);return pg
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
            await A.evaluate("setGame(2);setMode(71);0");await A.wait_for_timeout(500);await A.tap('#fr');await A.wait_for_timeout(400);await A.tap('#hostGo');await A.wait_for_timeout(1500);await A.evaluate("$('#inv').classList.remove('open');0")
            B=await page('http://127.0.0.1:%d/'%H.port,'0','Ben');await B.wait_for_timeout(2500);await B.tap('.sv');await B.wait_for_timeout(2500)
            q="({pl:playing,wg:waitGo,n:others.size,md:mode,sg:me.sg,x:me.x|0})";print('A',await A.evaluate(q),'B',await B.evaluate(q))
            await A.wait_for_timeout(1500);await A.evaluate("adminStart();0");await A.wait_for_timeout(6500)
            for pg in(A,B):await pg.evaluate("me.x=me.safeX=RL.len-560;me.y=0;me.spT=now+90;0")
            await A.wait_for_timeout(900);q="({hp:boGet(0).hp,dead:!!boGet(0).dead,lage:boP(boGet(0)).slice(0,3).map(v=>Math.round(v)),sg:me.sg,n:others.size})"
            r=await asyncio.gather(A.evaluate(q),B.evaluate(q));print('Boss vorher',r)
            await A.evaluate("boSchlag(boGet(0),3);0");await B.evaluate("boSchlag(boGet(0),2);0");await A.wait_for_timeout(500);print('nach 3+2',await asyncio.gather(A.evaluate(q),B.evaluate(q)))
            await B.evaluate("boSchlag(boGet(0),9);0");await A.wait_for_timeout(600);print('tot',await asyncio.gather(A.evaluate(q),B.evaluate(q)));await A.wait_for_timeout(4000);print('weiter',await asyncio.gather(A.evaluate(q),B.evaluate(q)))
            run[0]=False
            F=await page('file:///home/claude/jump/index.html','localStorage.setItem("hbn",2)','Datei');await F.wait_for_timeout(2500);await F.evaluate("setGame(2);setMode(71);$('#go').click();0");await F.wait_for_timeout(9000);print('Datei',await F.evaluate("({n:others.size,o:[...others.values()].map(o=>[o.name,Math.round(o.mp)]),w:WUCHT.ok&&WUCHT.phys,err:window.botErr&&''+window.botErr})"))
            await F.evaluate("WUCHT.umschalten();WUCHT.blut(me.x+80,me.y+60,60);WUCHT.truemmer({x:me.x+90,y:me.y+90,n:20,art:['ziegel','knochen']});0");await F.wait_for_timeout(250);await F.screenshot(path='test/out/direkt.png')
            print('Fehler',er or 'keine');await b.close()
    finally:srv.kill();H.p.kill()
asyncio.run(main())
