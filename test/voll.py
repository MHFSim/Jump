"""Ein ganzes Rennen: der Spieler wird vom Programm gesteuert (springt, schlägt), zählt Tode, Bosse, Zeiten."""
import asyncio,subprocess,json,sys,time
from playwright.async_api import async_playwright
SEC=int(sys.argv[1]) if len(sys.argv)>1 else 270
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8128','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']);c=await b.new_context(viewport={'width':300,'height':650},device_scale_factor=.6);pg=await c.new_page();er={}
            pg.on('pageerror',lambda e:er.__setitem__((e.stack or str(e))[:500],er.get((e.stack or str(e))[:500],0)+1))
            await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',3);localStorage.setItem('lang','de')}catch(e){}")
            await pg.goto('http://127.0.0.1:8128/index.html');await pg.wait_for_timeout(3000);await pg.evaluate("setGame(2);setMode(71);$('#go').click();0")
            await pg.evaluate("""()=>{window.LOGG=[];let ls=-1,ld=0,lb=0,wt=0;const g0=runDie,cs={};window.CS=cs;window.runDie=c=>{cs[c]=(cs[c]||0)+1;g0(c)};window.fr=[];let lt=performance.now();const o0=requestAnimationFrame;(function f(){const t=performance.now();fr.push(t-lt);if(fr.length>4000)fr.shift();lt=t;o0(f)})();
              setInterval(()=>{if(!playing||waitGo||now<roundStart||me.mxl)return;if(me.sg!==ls){ls=me.sg;LOGG.push([ls,Math.round(now-roundStart),me.deaths|0,WUCHT.zahl()])}
                try{const bo=boLive();if(RUN&&me.boIn&&bo){const q=boP(bo),r=60+(q[3]-.6)*BC*400;if(q[5]!==2&&q[3]>.58&&q[3]<.94&&Math.abs(Math.abs(q[0]-me.x)-r)<70&&me.jumps===0)runJump();if(Math.abs(q[0]-me.x)<118&&Math.random()<.35)act('punch')}
                  else if(RUN){botRun(me,.8);const c=rChunk(Math.floor((me.x+70)/600));if((me.hoN||WUCHT.horde.mobs.some(m=>Math.abs(m.x-me.x)<110)||c.wall.some(q=>!q.q&&q.x-me.x<110&&q.x>me.x))&&Math.random()<.4)act('punch')}
                  else{botHop(me,.8);if(WUCHT.horde.mobs.some(m=>Math.hypot(m.x-me.x,m.y-me.y)<110)&&Math.random()<.4)act('punch')}if(me.item&&Math.random()<.01)act('item')}catch(e){window.te=e}},33)}""")
            t0=time.time()
            while time.time()-t0<SEC:
                await pg.wait_for_timeout(10000);w=await pg.evaluate("[winInfo&&winInfo.name,te=window.te&&(''+te.stack).slice(0,300)]")
                if w[0] or w[1]:print(w);break
            print(json.dumps(await pg.evaluate("({log:LOGG,tode:me.deaths,arten:CS,sg:me.sg,x:me.x|0,run:RUN,o:[...others.values()].map(o=>[o.name,o.sg,Math.round(o.mp/10),o.dth]),bot:window.botErr&&(''+window.botErr.stack).slice(0,300),ms:WUCHT.ms,dir:WUCHT.direkt,fr:(a=>{a=[...a].sort((x,y)=>x-y);return[a[a.length>>1],a[a.length*.95|0]]})(fr)})"),ensure_ascii=False))
            await pg.screenshot(path='test/out/voll.png');print('Fehler:',er or 'keine');await b.close()
    finally:srv.kill()
asyncio.run(main())
