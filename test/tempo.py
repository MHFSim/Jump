import asyncio,subprocess
from playwright.async_api import async_playwright
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8125','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox'])
            for md in(0,31,71):
                for n in(0,3,5):
                    c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1);pg=await c.new_page();await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',%d)}catch(e){}"%n)
                    await pg.goto('http://127.0.0.1:8125/index.html');await pg.wait_for_timeout(1800);cd=await c.new_cdp_session(pg);await pg.evaluate(f"setGame(gOf({md}));setMode({md});$('#go').click();0");await pg.wait_for_timeout(7000);await cd.send('Emulation.setCPUThrottlingRate',{'rate':4})
                    r=await pg.evaluate("""()=>new Promise(r=>{const o=frame,z=[];let bt=0;const t0=Bots.tick.bind(Bots);Bots.tick=d=>{const a=performance.now();t0(d);bt+=performance.now()-a};let i=0;const go=()=>{const a=performance.now();const raf=requestAnimationFrame;window.requestAnimationFrame=()=>0;frame(last+16.7);window.requestAnimationFrame=raf;z.push(performance.now()-a);if(++i<150)setTimeout(go,0);else{z.sort((a,b)=>a-b);r([z[75].toFixed(1),z[142].toFixed(1),(bt/150).toFixed(1)])}};go()})""")
                    print('Modus',md,'Gegner',n,'ms/Bild Mitte',r[0],'95%',r[1],'davon Gegner',r[2],flush=True);await c.close()
            await b.close()
    finally:srv.kill()
asyncio.run(main())
