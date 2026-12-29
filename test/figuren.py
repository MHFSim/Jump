import asyncio
from playwright.async_api import async_playwright
J="""()=>{const c=document.createElement('canvas');c.width=1200;c.height=760;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,1200,760);FG='#000';BG='#fff';
 for(let i=0;i<NCH;i++){x.save();x.translate(50+i%12*100,100+(i/12|0)*130);x.scale(1.6,1.6);drawDude(x,{skin:i,col:i%12,ci:i%12,face:1,sq:0,vx:0,vy:0,e:{},punchT:-9},1,false);x.restore();x.fillStyle='#000';x.font='12px sans-serif';x.textAlign='center';x.fillText(i+' '+CHARS[i],50+i%12*100,122+(i/12|0)*130)}
 const K=[...ITEMS,...GOLD,'punch','shoot','spit','taunt'];K.forEach((k,i)=>{x.save();x.translate(40+i%16*74,300+(i/16|0)*78);x.scale(1.4,1.4);icon(x,k,'#000','#fff');x.restore();x.font='9px sans-serif';x.fillText(k,40+i%16*74,338+(i/16|0)*78)});
 BGO.forEach((f,i)=>{x.save();x.translate(45+i%14*82,560+(i/14|0)*90);x.lineWidth=2.2;x.strokeStyle='#000';x.lineJoin=x.lineCap='round';f(x,2,1);x.restore();x.fillText(i,45+i%14*82-30,560+(i/14|0)*90+40)});return c.toDataURL()}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport={'width':390,'height':844});await pg.add_init_script('window.NOLAN=1');await pg.goto('file:///home/claude/letsjump/index.html');await pg.wait_for_timeout(500)
        import base64;open('test/figuren.png','wb').write(base64.b64decode((await pg.evaluate(J)).split(',')[1]));await b.close()
asyncio.run(main())
