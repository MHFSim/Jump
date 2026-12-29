"""Zeigt jeden Gegner und jedes Hindernis aus RENN! einmal, je Art aus zwei Welten."""
import asyncio,subprocess
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8126','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox']);c=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1.4);pg=await c.new_page();pg.on('pageerror',lambda e:print('ERR',(e.stack or str(e))[:300]))
            await pg.add_init_script("window.NOLAN=1;try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',0);localStorage.setItem('lang','en')}catch(e){}")
            await pg.goto('http://127.0.0.1:8126/index.html');await pg.wait_for_timeout(2200);await pg.evaluate("setGame(1);setMode(32);$('#go').click();0");await pg.wait_for_timeout(5200)
            L=await pg.evaluate("""()=>{const F={},add=(k,x,z)=>{(F[k]=F[k]||[]).push([x,z])};for(let i=1;i<RL.len/600-2;i++){const c=rChunk(i),z=SECB.findIndex(s=>i*600/RL.len<s);for(const k in c){const v=c[k];if(k==='gaps'||k==='box'||k==='boxes')continue;if(k==='en')for(const e of v)add('gegner'+e.ty,e.x,z);else if(Array.isArray(v))for(const o of v){const x=typeof o==='number'?o:Array.isArray(o)?o[0]:o.x;if(typeof x==='number')add(k,x,z)}else if(v&&typeof v.x==='number')add(k,v.x,z)}}
              const R=[];for(const k in F){const a=F[k],n=[a[0],a.find(q=>q[1]!==a[0][1]),k==='sign'?a[a.length-1]:null].filter(Boolean);for(const q of n)R.push([k,...q])}return R}""")
            print(len(L),sorted({l[0] for l in L}));T=[]
            await pg.evaluate("window.hx=0;setInterval(()=>{if(!hx)return;const q=hx-150;Object.assign(me,{x:q,y:rH(hx)+420,vy:0,vx:0,rsT:0,spT:now+1,e:{},safeX:q});camX=hx-RW*.5;rcy=rH(hx);rWall=q-2000},4);0")
            for k,x,z in L:
                await pg.evaluate("x=>{hx=x}",x);await pg.wait_for_timeout(330);await pg.screenshot(path='/tmp/g.png');im=Image.open('/tmp/g.png').convert('RGB');W,H=im.size;im=im.crop((0,int(H*.36),W,int(H*.80))).resize((290,276));ImageDraw.Draw(im).text((5,5),f'{k} W{z}',fill='red');T.append(im)
            await b.close()
        N=24
        for s in range(0,len(T),N):
            q=T[s:s+N];S=Image.new('RGB',(6*294,(len(q)+5)//6*280),'white')
            for i,im in enumerate(q):S.paste(im,(i%6*294,i//6*280))
            S.save(f'test/galerie{s//N}.png');print('galerie',s//N)
    finally:srv.kill()
asyncio.run(main())
