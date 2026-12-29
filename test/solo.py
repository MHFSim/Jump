import asyncio,sys,subprocess,time,json
from playwright.async_api import async_playwright
MODES=eval(sys.argv[1]);SEC=int(sys.argv[2]);S=int(sys.argv[3]) if len(sys.argv)>3 else 1
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8123','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox'])
            for md in MODES:
                c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=1);pg=await c.new_page();er={}
                pg.on('pageerror',lambda e:er.__setitem__((e.stack or str(e))[:300],er.get((e.stack or str(e))[:300],0)+1))
                await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbs',%d)}catch(e){}"%S)
                await pg.goto('http://127.0.0.1:8123/index.html');await pg.wait_for_timeout(2300)
                await pg.evaluate(f"setGame(gOf({md}));setMode({md});$('#go').click();0");t0=time.time();await pg.wait_for_timeout(1300)
                if md==MODES[0]:await pg.screenshot(path='test/so0.png')
                q="({w:waitGo,rs:+(roundStart-now).toFixed(1),n:others.size,me:[me.x|0,me.y|0],o:[...others.values()].map(o=>[o.name,Math.round((MIX?o.mp:RUN?o.rx:o.ry)/10),o.dth|0,o.in,o.hits]),err:window.botErr&&(window.botErr.stack||''+window.botErr).slice(0,300),win:winInfo&&winInfo.name,r:round})"
                print(md,'nach 1,3s',json.dumps(await pg.evaluate(q),ensure_ascii=False))
                for k in range(3):
                    await pg.wait_for_timeout(SEC*1000//3);print('  ',json.dumps(await pg.evaluate(q),ensure_ascii=False)[:420])
                await pg.screenshot(path=f'test/so{md}.png');print('  Fehler:',er or 'keine',flush=True);await c.close()
            await b.close()
    finally:srv.kill()
asyncio.run(main())
