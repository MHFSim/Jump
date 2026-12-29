import asyncio,subprocess,sys
from playwright.async_api import async_playwright
from PIL import Image
LG=sys.argv[1] if len(sys.argv)>1 else 'en'
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8127','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6);im=[]
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,has_touch=True);pg=await c.new_page();pg.on('pageerror',lambda e:print('ERR',(e.stack or str(e))[:300]))
            await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',2);localStorage.setItem('lang','%s')}catch(e){}"%LG)
            await pg.goto('http://127.0.0.1:8127/index.html');await pg.wait_for_timeout(2200);await pg.evaluate("setGame(0);setMode(0);$('#go').click();0");await pg.wait_for_timeout(6500);await pg.evaluate("Bots.list.forEach(b=>b.api.tick=()=>{});0")
            async def s(n,js,w):
                await pg.evaluate("Object.assign(me,{e:{},imT:0,x:200,y:300,vy:300,out:false});spatT=0;inkT=0;birds.length=0;0");await pg.evaluate(js+";0");await pg.wait_for_timeout(w);await pg.screenshot(path=f'test/e_{n}.png');im.append(n)
            O="[...others.keys()][0]"
            await s('wasser',f"gotHit('spit',{O},1,'')",350);await s('blase',f"applyCurse('flex',others.get({O}),{{}})",450);await s('ei',"birds.push({to:Net.id,t:0})",1330);await s('ei2',"birds.push({to:Net.id,t:0})",1900);await s('schutz',f"gotHit('punch',{O},1,'')",900);await s('duese',f"applyCurse('pups',others.get({O}),{{}})",400)
            print('Schutz: 2. Treffer wirkt?',await pg.evaluate(f"(()=>{{me.imT=0;me.e={{}};gotHit('punch',{O},1,'');const a=me.e.stun;me.e.stun=0;now+=.1;gotHit('punch',{O},1,'');const b=me.e.stun;now+=4;gotHit('punch',{O},1,'');return [a,b,me.e.stun]}})()"))
            await pg.evaluate("$('#taunts').style.display='none';act('taunt')");await pg.wait_for_timeout(300);await pg.screenshot(path='test/e_spruch.png');im.append('spruch');await b.close()
        z=Image.new('RGB',(len(im)*215,464),'white')
        for i,n in enumerate(im):z.paste(Image.open(f'test/e_{n}.png').convert('RGB').resize((212,459)),(i*215,2))
        z.save('test/effekte.png')
    finally:srv.kill()
asyncio.run(main())
