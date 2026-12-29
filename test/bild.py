import asyncio,subprocess
from playwright.async_api import async_playwright
from PIL import Image
import sys
LG=sys.argv[1] if len(sys.argv)>1 else ''
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8123','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6);F=[]
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox'])
            async def shot(pg,n):await pg.screenshot(path=f'test/b_{n}.png');F.append(n)
            for w,h in((390,844),(360,640)):
                c=await b.new_context(viewport={'width':w,'height':h},has_touch=True,device_scale_factor=2);pg=await c.new_page();pg.on('pageerror',lambda e:print('ERR',(e.stack or str(e))[:300]))
                LB="window.LANB={search(){},host:()=>JSON.stringify({ip:'192.168.178.23',port:47800}),ip:()=>'192.168.178.24',send(){},info(){},stop(){},leave(){},join(){}};" 
                await pg.add_init_script(LB+"try{localStorage.setItem('hs','17');localStorage.setItem('hf','1');'"+LG+"'&&localStorage.setItem('lang','"+LG+"')}catch(e){}")
                await pg.goto('http://127.0.0.1:8123/index.html');k=f'{w}'
                if w==390:await pg.wait_for_timeout(700);await shot(pg,k+'splash')
                await pg.wait_for_timeout(2300);await shot(pg,k+'menu0')
                await pg.evaluate("setGame(2);lanEv([['f','192.168.178.9',JSON.stringify({v:NETV,port:47800,n:'Anna',c:4,md:71,wg:1,num:3})]])");await pg.wait_for_timeout(900);await shot(pg,k+'menu2')
                await pg.tap('#fr');await pg.wait_for_timeout(500);await shot(pg,k+'freunde')
                await pg.tap('#hostGo');await pg.wait_for_timeout(500);await shot(pg,k+'einladen')
                await pg.tap('#ivX');await pg.wait_for_timeout(700);await shot(pg,k+'warte')
                await pg.evaluate("Net.close();leaveGame()");await pg.wait_for_timeout(600);await pg.evaluate("setGame(1)");await pg.tap('#go');await pg.wait_for_timeout(700);await shot(pg,k+'how')
                await pg.tap('#hwGo');await pg.wait_for_timeout(6500);await shot(pg,k+'renn');await pg.tap('#menuBtn');await pg.wait_for_timeout(400);await shot(pg,k+'pause')
                await pg.evaluate("leaveGame()");await pg.wait_for_timeout(600);await pg.tap('#gear');await pg.wait_for_timeout(500);await shot(pg,k+'einst')
            await b.close()
        for w,h in((390,844),(360,640)):
            L=[n for n in F if n.startswith(str(w))];s=Image.new('RGB',(min(5,len(L))*300,(-(-len(L)//5))*int(300*h/w+6)),'white')
            for i,n in enumerate(L):s.paste(Image.open(f'test/b_{n}.png').convert('RGB').resize((294,int(294*h/w))),(i%5*300,i//5*int(300*h/w+6)))
            s.save(f'test/uebersicht{w}.png')
    finally:srv.kill()
asyncio.run(main())
