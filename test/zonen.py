import asyncio,subprocess,sys
from playwright.async_api import async_playwright
from PIL import Image
L=sys.argv[1] if len(sys.argv)>1 else 'de'
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8126','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1);pg=await c.new_page();pg.on('pageerror',lambda e:print('ERR',(e.stack or str(e))[:300]))
            await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',0);localStorage.setItem('lang','%s')}catch(e){}"%L)
            await pg.goto('http://127.0.0.1:8126/index.html');await pg.wait_for_timeout(2200);await pg.evaluate("setGame(1);setMode(32);$('#go').click();0");await pg.wait_for_timeout(5200);im=[]
            for z in range(9):
                await pg.evaluate("z=>{const a=z?SECB[z-1]:0,x=RL.len*(a+(SECB[z]-a)*.35);let q=x;for(let i=0;i<80&&rGap(q);i++)q+=20;Object.assign(me,{x:q,y:rH(q)+5,vy:0,rsT:0,spT:now+1,e:{},safeX:q});camX=q-RW*.24;rcy=rH(q);rWall=q-(z%3===0?170:900)}",z);await pg.wait_for_timeout(700)
                if z%2:await pg.evaluate("me.spT=0;runDie('%s')"%['saw','crush','spk','en'][z//2%4]);await pg.wait_for_timeout(280)
                await pg.screenshot(path=f'test/z{z}.png');im.append(f'test/z{z}.png')
            await b.close()
        s=Image.new('RGB',(9*200,434),'white')
        for i,f in enumerate(im):s.paste(Image.open(f).convert('RGB').resize((198,428)),(i*200,3))
        s.save('test/zonen.png')
    finally:srv.kill()
asyncio.run(main())
