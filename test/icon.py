import asyncio,base64
from playwright.async_api import async_playwright
from PIL import Image
J="""(mode)=>{const N=1024,c=document.createElement('canvas');c.width=c.height=N;const x=c.getContext('2d');
 if(mode!=='vorne'){const g=x.createLinearGradient(0,0,0,N);g.addColorStop(0,'#1fa9e6');g.addColorStop(1,'#7fe3f7');x.fillStyle=g;x.fillRect(0,0,N,N);
  x.save();x.translate(512,500);x.fillStyle='rgba(255,255,255,.20)';for(let i=0;i<14;i++){x.rotate(Math.PI/7);x.beginPath();x.moveTo(0,0);x.lineTo(-75,-900);x.lineTo(75,-900);x.fill()}x.restore();
  x.fillStyle='#e9fbff';for(const L of[[[190,330,46],[250,300,64],[318,332,44]],[[745,400,38],[800,376,54],[858,402,36]]]){x.beginPath();for(const[a,b,r]of L){x.moveTo(a+r,b);x.arc(a,b,r,0,7)}x.fill()}}
 if(mode!=='hinten'){if(mode==='ganz'){x.translate(512,500);x.scale(1.22,1.22);x.translate(-512,-520)}x.lineJoin=x.lineCap='round';
  // Plattform
  const Y=715;x.fillStyle='#000';rr(x,255,Y+14,514,92,46);x.fill();x.fillStyle='#2f9e4f';x.strokeStyle='#000';x.lineWidth=20;rr(x,265,Y,494,82,41);x.fill();x.save();x.clip();x.fillStyle='#6fe07f';x.fillRect(255,Y,520,38);x.restore();rr(x,265,Y,494,82,41);x.stroke();
  // Schwung
  x.strokeStyle='#fff';x.lineWidth=20;for(const[d,h]of[[-185,64],[0,0],[185,64]]){if(!d)continue;x.beginPath();x.moveTo(512+d,Y-46);x.lineTo(512+d,Y-46-h);x.stroke()}x.beginPath();x.ellipse(512,Y-34,120,20,0,Math.PI*1.08,Math.PI*1.92);x.stroke();
  // Figur: springender Toast
  x.save();x.translate(512,Y-92);x.scale(6.9,6.9);FG='#000';BG='#fff';drawDude(x,{skin:17,col:1,ci:1,face:1,sq:-.22,vx:0,vy:380,e:{},punchT:-9},.35,false);x.restore()}
 return c.toDataURL('image/png')}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page(viewport={'width':390,'height':844});await pg.add_init_script('window.NOLAN=1');await pg.goto('file:///home/claude/letsjump/index.html');await pg.wait_for_timeout(500)
        for m in('ganz','vorne','hinten'):open(f'store/ic_{m}.png','wb').write(base64.b64decode((await pg.evaluate(J,m)).split(',')[1]))
        await b.close()
    R='android/app/src/main/res/mipmap-xxxhdpi/'
    v=Image.open('store/ic_vorne.png');h=Image.open('store/ic_hinten.png').convert('RGB');g=Image.open('store/ic_ganz.png').convert('RGB')
    # Vordergrund in den sicheren Bereich (innere 66 von 108)
    f=Image.new('RGBA',(1024,1024));k=v.resize((820,820),Image.LANCZOS);f.paste(k,(102,92),k);f.resize((432,432),Image.LANCZOS).save(R+'ic_vorne.png');h.resize((432,432),Image.LANCZOS).save(R+'ic_hinten.png')
    from PIL import ImageDraw
    m=Image.new('L',(1024,1024));ImageDraw.Draw(m).rounded_rectangle((0,0,1023,1023),230,fill=255);r=g.convert('RGBA');r.putalpha(m);r.resize((192,192),Image.LANCZOS).save(R+'ic_launcher.png');g.resize((512,512),Image.LANCZOS).save('store/symbol-512.png')
    # Vorschau: rund und eckig wie auf dem Handy
    a=Image.alpha_composite(h.convert('RGBA'),f);z=Image.new('RGB',(900,320),'#dfe6ee');cr=a.crop((171,171,853,853)).resize((280,280),Image.LANCZOS)
    c=Image.new('L',(280,280));ImageDraw.Draw(c).ellipse((0,0,279,279),fill=255);z.paste(cr,(15,20),c);q=Image.new('L',(280,280));ImageDraw.Draw(q).rounded_rectangle((0,0,279,279),70,fill=255);z.paste(cr,(310,20),q);z.paste(cr.resize((72,72),Image.LANCZOS),(640,120));z.paste(g.resize((180,180)),(715,70));z.save('test/icon.png')
asyncio.run(main())
