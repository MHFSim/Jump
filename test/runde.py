import asyncio,subprocess,json
from playwright.async_api import async_playwright
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8124','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox'])
            c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,device_scale_factor=1);pg=await c.new_page();er={};pg.on('pageerror',lambda e:er.__setitem__((e.stack or str(e))[:300],1))
            await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',5);localStorage.setItem('hbs',2)}catch(e){}")
            await pg.goto('http://127.0.0.1:8124/index.html');await pg.wait_for_timeout(2300);await pg.evaluate("setGame(1);setMode(31);$('#go').click();0")
            q="({r:round,ov:roundOver,win:winInfo&&winInfo.name,list:winInfo&&winInfo.list.map(x=>x.n+' '+x.v),o:[...others.values()].map(o=>o.name+' '+Math.round(o.rx/10)+' †'+o.dth+' ★'+o.wins)})"
            # Pause: Uhr bleibt stehen
            await pg.wait_for_timeout(9000);await pg.evaluate("pauseOn(true)");a=await pg.evaluate("[now,dnow()-Date.now(),[...others.values()].map(o=>o.rx|0).join()].join('|')");await pg.wait_for_timeout(6000);z=await pg.evaluate("[now,[...others.values()].map(o=>o.rx|0).join(),others.size].join('|')");await pg.evaluate("pauseOn(false)");await pg.wait_for_timeout(1500);print('Pause vorher',a,'nach 6 s',z,'danach',await pg.evaluate("others.size+' '+paused()+' T-Versatz '+Math.abs(dnow()/1000%100000-T).toFixed(2)"),flush=True)
            for i in range(26):
                await pg.wait_for_timeout(8000);s=await pg.evaluate(q)
                if i%5==0 or s['ov']:print(json.dumps(s,ensure_ascii=False)[:520],flush=True)
                if s['r']==2:print('Runde 2 läuft',json.dumps(s,ensure_ascii=False)[:300]);break
            print(er or 'keine Fehler');await b.close()
    finally:srv.kill()
asyncio.run(main())
