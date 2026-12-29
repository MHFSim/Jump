"""Bilder für die Store-Seite aus echten Spielszenen: 6 Screenshots (1080x1920) je Sprache und das Titelbild (1024x500)."""
import asyncio,subprocess,json
from playwright.async_api import async_playwright
from PIL import Image
T={'en':['Hop up to the sky','Run through nine wild worlds','Two games in one race','Same Wi-Fi, same chaos','Pick your Boinkie','Bubbles, splashes, giant hammers'],
   'de':['Hüpf bis in den Himmel','Renn durch neun wilde Welten','Zwei Spiele in einem Rennen','Ein WLAN, viel Chaos','Such dir deinen Boinkie aus','Seifenblasen, Wasser, Riesenhammer']}
C=['#38c6ee','#ff8a3d','#8a4dff','#ffd400','#ff5f8f','#2fbf6b']
AUTO="window.au=setInterval(()=>{if(!playing||waitGo||now<roundStart)return;if(MIX&&me.mxl)return;if(RUN)botRun(me,1);else botHop(me,1)},16);0"
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8131','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);await asyncio.sleep(.6)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--no-sandbox'])
            for lg in('en','de'):
                async def seite(skin,col,name,bots=4):
                    c=await b.new_context(viewport={'width':360,'height':620},device_scale_factor=2.7,has_touch=True);pg=await c.new_page()
                    await pg.add_init_script("{const D=Date,o=new D(2027,5,12,12).getTime()-D.now();window.Date=class extends D{constructor(...a){a.length?super(...a):super(D.now()+o)}static now(){return D.now()+o}}}if(window===top)window.LANB={search(){},host:()=>JSON.stringify({ip:'192.168.1.23',port:47800}),ip:()=>'192.168.1.24',send(){},info(){},stop(){},leave(){},join(){}};try{for(const g of [0,1,2])localStorage.setItem('hh'+g,1);localStorage.setItem('hbn',%d);localStorage.setItem('hs',%d);localStorage.setItem('hf',%d);localStorage.setItem('hn','%s');localStorage.setItem('hb',5230);localStorage.setItem('hw',12);localStorage.setItem('lang','%s')}catch(e){}"%(bots,skin,col,name,lg))
                    await pg.goto('http://127.0.0.1:8131/index.html');await pg.wait_for_timeout(2600);return c,pg
                async def los(pg,g,m,w):
                    await pg.evaluate(f"setGame({g});setMode({m});$('#go').click();0");await pg.evaluate(AUTO);await pg.wait_for_timeout(w)
                R=[]
                async def shot(pg,i):await pg.screenshot(path=f'store/roh_{lg}{i}.png')
                c,pg=await seite(17,1,'Toasty');await los(pg,0,0,11500);await shot(pg,0)
                # 6: Seifenblase und Wasser
                await pg.evaluate("{const L=[...others.values()].filter(o=>Math.abs(o.ry-me.y)<420);clearInterval(au);me.e={};me.imT=now+9;const a=L[0],b=L[1];setInterval(()=>{if(a){a.e.kopflos=1}if(b){b.e.hammer=1;b.e.riese=0}me.e.kopflos=2},5);ringFx(me.x,me.y,90);ftext(me.x,me.y+110,_t('SEIFENBLASE!','BUBBLE!'),26);spatC='#55bdf5';spatT=2.4;spats=[{x:.16,y:.62,r:34,d:.5},{x:.88,y:.3,r:42,d:.3}];addFeed((a?a.name:'Noodle')+_t(' spritzt dich nass',' splashes you'))}0");await pg.wait_for_timeout(260);await shot(pg,5);await c.close()
                c,pg=await seite(22,8,'Cherry');await los(pg,1,32,5200);await pg.evaluate("{const z=2,a=SECB[z-1],x=RL.len*(a+(SECB[z]-a)*.3);let q=x;for(let i=0;i<80&&rGap(q);i++)q+=20;Object.assign(me,{x:q,y:rH(q)+5,vy:0,rsT:0,spT:now+3,e:{},safeX:q});camX=q-RW*.24;rcy=rH(q);rWall=q-900;for(const l of Bots.list){const m=l.api.me;const d=q+30+Math.random()*190;Object.assign(m,{x:d,y:rH(d)+40,vy:200,rsT:0,safeX:d})}}0");await pg.wait_for_timeout(3600);await shot(pg,1);await c.close()
                c,pg=await seite(16,6,'Octo');await los(pg,2,71,17500);await shot(pg,2);await c.close()
                c,pg=await seite(20,2,'Luna');await pg.evaluate("setGame(2);$('#fr').click();$('#hostGo').click();0");await pg.wait_for_timeout(900);await shot(pg,3);await c.close()
                c,pg=await seite(17,1,'Toasty');await pg.evaluate("""()=>{requestAnimationFrame=()=>0;const c=document.createElement('canvas');c.width=972;c.height=1674;c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:99';document.body.append(c);const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,1674);g.addColorStop(0,'#7fdcfb');g.addColorStop(1,'#eafaff');x.fillStyle=g;x.fillRect(0,0,972,1674);FG='#000';BG='#fff';
                  for(let i=0;i<24;i++){const X=130+i%4*237,Y=250+(i/4|0)*266;x.fillStyle='#000';rr(x,X-88,Y+6,176,34,17);x.fill();x.fillStyle='#4fc46a';rr(x,X-82,Y+8,164,24,12);x.fill();x.save();x.translate(X,Y-(i*7%3)*13);x.scale(2.75,2.75);drawDude(x,{skin:i,col:(i*5+1)%12,ci:(i*5+1)%12,face:i%2?-1:1,sq:0,vx:0,vy:(i*7%3)?200:0,e:{},punchT:-9},i*.7,false);x.restore();x.font='900 27px system-ui';x.textAlign='center';x.fillStyle='#000';x.fillText(CHARS[i],X,Y+74)}}""");await shot(pg,4);await c.close()
                # Rahmen mit Überschrift
                for i in range(6):
                    c=await b.new_context(viewport={'width':1080,'height':1920},device_scale_factor=1);pg=await c.new_page()
                    import base64;d=base64.b64encode(open(f'store/roh_{lg}{i}.png','rb').read()).decode();hell=i==3
                    await pg.set_content(f"""<body style="margin:0;background:{C[i]};font-family:ui-rounded,system-ui,sans-serif;overflow:hidden"><div style="height:262px;display:grid;place-items:center;padding:0 50px;text-align:center;font-weight:900;font-size:78px;letter-spacing:-1px;line-height:1.02;color:{'#000' if hell else '#fff'};{'' if hell else '-webkit-text-stroke:14px #000;paint-order:stroke fill;'}text-wrap:balance">{T[lg][i]}</div><img src="data:image/png;base64,{d}" style="position:absolute;left:78px;top:272px;width:924px;border:12px solid #000;border-radius:58px;box-sizing:border-box"></body>""");await pg.wait_for_timeout(150)
                    await pg.screenshot(path='store/x.png');Image.open('store/x.png').convert('RGB').save(f'store/{lg}/screenshot-{i+1}.png');await c.close()
            # Titelbild
            c=await b.new_context(viewport={'width':1024,'height':500},device_scale_factor=1);pg=await c.new_page();await pg.add_init_script('window.NOLAN=1');await pg.goto('http://127.0.0.1:8131/index.html');await pg.wait_for_timeout(400)
            await pg.evaluate("""()=>{requestAnimationFrame=()=>0;const F=['#ffd400','#ff5f8f','#7be9f7','#39e05a','#ff9500','#b98cff','#ff5f5f','#ffd400'];document.body.innerHTML='<canvas id=z width=1024 height=500 style="position:fixed;inset:0"></canvas><div style="position:fixed;left:0;right:0;top:16px;text-align:center;font:900 128px/.98 ui-rounded,system-ui;letter-spacing:-2px;-webkit-text-stroke:24px #000;paint-order:stroke fill;filter:drop-shadow(0 12px 0 #000)">'+[...'BOINKIES'].map((l,i)=>'<span style="display:inline-block;color:'+F[i]+';margin:0 '+(l=='I'?9:1)+'px;transform:translateY('+(i%2?-9:7)+'px) rotate('+(i%2?4:-4)+'deg)">'+l+'</span>').join('')+'<br>'+[...'JUMP'].map((l,i)=>'<span style="display:inline-block;color:#fff;letter-spacing:4px;transform:translateY('+(i%2?-7:5)+'px) rotate('+(i%2?4:-4)+'deg)">'+l+'</span>').join('')+'</div>';
              const x=document.getElementById('z').getContext('2d'),g=x.createLinearGradient(0,0,0,500);g.addColorStop(0,'#1fa9e6');g.addColorStop(1,'#a9ecfb');x.fillStyle=g;x.fillRect(0,0,1024,500);x.save();x.translate(512,250);x.fillStyle='rgba(255,255,255,.16)';for(let i=0;i<18;i++){x.rotate(Math.PI/9);x.beginPath();x.moveTo(0,0);x.lineTo(-52,-900);x.lineTo(52,-900);x.fill()}x.restore();
              x.fillStyle='#e9fbff';for(const L of[[[70,70,30],[112,50,42],[158,72,28]],[[880,66,26],[920,48,38],[962,68,26]]]){x.beginPath();for(const[a,b,r]of L){x.moveTo(a+r,b);x.arc(a,b,r,0,7)}x.fill()}
              FG='#000';BG='#fff';[17,23,16,13,22,14,20].forEach((s,i)=>{const X=104+i*136,y=[452,424,456,440,456,424,452][i];x.fillStyle='#000';rr(x,X-56,y,112,28,14);x.fill();x.fillStyle='#4fc46a';rr(x,X-51,y+2,102,19,9);x.fill();x.save();x.translate(X,y-[26,4,30,6,22,3,30][i]);x.scale(2.15,2.15);drawDude(x,{skin:s,col:(i*3+1)%12,ci:(i*3+1)%12,face:i<3?1:-1,sq:0,vx:0,vy:i%2?0:260,e:{},punchT:-9},i*.9+.4,false);x.restore()})}""");await pg.wait_for_timeout(200)
            await pg.screenshot(path='store/x.png');Image.open('store/x.png').convert('RGB').save('store/titelbild-1024x500.png');await b.close()
        for lg in('en','de'):
            s=Image.new('RGB',(6*250,444),'white')
            for i in range(6):s.paste(Image.open(f'store/{lg}/screenshot-{i+1}.png').resize((244,434)),(i*250+3,5))
            s.save(f'test/store_{lg}.png')
    finally:srv.kill()
asyncio.run(main())
