"""CHAOS PUR brutal: spielt gezielte Szenen durch und macht Bilder."""
import asyncio,subprocess,json,sys
from playwright.async_api import async_playwright
from PIL import Image
ARG=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8127','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6);B=[]
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=ARG);c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True);pg=await c.new_page();er={}
            pg.on('pageerror',lambda e:er.__setitem__((e.stack or str(e))[:500],er.get((e.stack or str(e))[:500],0)+1));pg.on('console',lambda m:m.type in('error','warning') and print('LOG',m.text[:200]))
            await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',2);localStorage.setItem('lang','de')}catch(e){}")
            await pg.goto('http://127.0.0.1:8127/index.html');await pg.wait_for_timeout(3500)
            print('Modul',await pg.evaluate("[!!window.WUCHT,WUCHT.ok,WUCHT.gl,WUCHT.phys,WUCHT.fehler]"))
            async def bild(n):
                await pg.screenshot(path=f'test/out/{n}.png');B.append(n)
            Z="JSON.stringify({sg:me.sg,x:me.x|0,y:me.y|0,t:me.deaths,run:RUN,w:WUCHT.zahl(),bo:boOn()&&boOn().hp,err:window.botErr&&(''+(window.botErr.stack||window.botErr)).slice(0,300)})"
            await pg.evaluate("setGame(2);setMode(71);0");await pg.wait_for_timeout(400);await bild('menue')
            await pg.evaluate("$('#go').click();0");await pg.wait_for_timeout(5600);await bild('start');print(await pg.evaluate(Z))
            # Mauer
            await pg.evaluate("window.zuW=()=>{for(let i=1;i<9;i++)for(const q of rChunk(i).wall)if(!q.q&&q.x>me.x+60)return q};{const q=zuW();window.wq=q&&[q.k,q.x|0];if(q){me.x=me.safeX=q.x-150;me.y=rH(me.x);me.spT=now+3}}0");await pg.wait_for_timeout(430);await bild('haus1');await pg.evaluate("act('punch');0");await pg.wait_for_timeout(260);await bild('haus2');print(await pg.evaluate('wq'),await pg.evaluate(Z))
            # Horde
            await pg.evaluate("me.x=me.safeX=1190;me.y=rH(1190);me.spT=now+1;0");await pg.wait_for_timeout(2100);await bild('horde1');print(await pg.evaluate(Z));await pg.wait_for_timeout(500);await pg.evaluate("me.cd.punch=0;act('punch');0");await pg.wait_for_timeout(200);await bild('horde2');print(await pg.evaluate(Z))
            # Endgegner
            await pg.evaluate("me.rsT=0;WUCHT.horde.leeren();me.x=me.safeX=RL.len-640;me.y=0;me.spT=now+60;0");await pg.wait_for_timeout(1300);await bild('boss1');print(await pg.evaluate(Z))
            await pg.wait_for_timeout(1500);await bild('boss1b')
            await pg.evaluate("window.bi=setInterval(()=>{const b=boLive();if(!b||!me.boIn)return;const q=boP(b);if(Math.abs(q[0]-me.x)<125){me.cd.punch=0;act('punch')}},260);0");await pg.wait_for_timeout(1800);await bild('boss2');print(await pg.evaluate(Z))
            await pg.evaluate("boSchlag(boOn(),99);0");await pg.wait_for_timeout(330);await bild('boss3');await pg.wait_for_timeout(1000);await bild('boss4');print(await pg.evaluate(Z))
            await pg.wait_for_timeout(3500);print(await pg.evaluate(Z));await bild('huepf1')
            await pg.evaluate("if(!RUN){me.y=1290;me.vy=700;me.spT=now+1}0");await pg.wait_for_timeout(1500);await bild('huepf2');print(await pg.evaluate(Z));await pg.evaluate("me.cd.punch=0;act('punch');0");await pg.wait_for_timeout(200);await bild('huepf3')
            for sg in(2,4,6,8):
                await pg.evaluate("i=>{mxEnter(i,'cut');me.x=me.safeX=RL.len-640;me.y=rH(me.x);me.vy=0;me.spT=now+60}",sg);await pg.wait_for_timeout(2600);await bild(f'boss_s{sg}');print(await pg.evaluate(Z))
            await pg.evaluate("me.spT=0;me.boIn=0;boLive().hp=99;me.x=RL.len-1100;runDie('saw');0");await pg.wait_for_timeout(300);await bild('tod');print(await pg.evaluate(Z))
            print('Fehler:',er or 'keine');await b.close()
    finally:srv.kill()
    for s in range(0,len(B),6):
        q=B[s:s+6];S=Image.new('RGB',(6*330,716),'white')
        for i,n in enumerate(q):im=Image.open(f'test/out/{n}.png').convert('RGB').resize((326,706));S.paste(im,(i*330,5))
        S.save(f'test/out/_b{s//6}.png');print('_b',s//6,q)
asyncio.run(main())
