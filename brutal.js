// ───────────────────────── BRUTAL: CHAOS PUR mit Zerstörung, Horden und Endgegnern ─────────────────────────
// Wirkung (Trümmer, Blut, Töne) kommt aus dem Wucht-Modul. Fehlt es, läuft das Spiel ohne diese Effekte weiter.
if(!BOT){const q=$('#wu');if(q){const s=document.createElement('script');s.textContent=q.textContent;q.remove();setTimeout(()=>{document.head.appendChild(s);if(window.WUCHT)WUCHT.start().then(()=>{const f=()=>{if(WUCHT.vorbereiten())setTimeout(f,30)};f()})},60)}}
const WU=()=>!BOT&&window.WUCHT&&WUCHT.ok?WUCHT:null,BRED=['#d3001f','#b3001a','#8d0016','#e01230'];
let hitS=0,zk=0,bluT=0,bluL=[],brK=0,brKT=-9,brHint=0,bBite=0,brWk=0;
const wut=()=>has(me,'wut')||has(me,'rocket');
function hau(ms,z=.04){if(CALM||BOT)return;hitS=Math.max(hitS,ms/1000);zk=Math.max(zk,z)}
function ton(k,v=1,r=1){const w=WU();if(w&&snd&&AC)w.ton(AC,SB,k,v,r)}
function schirmBlut(n){if(BOT||CALM)return;bluT=Math.min(3.4,bluT+1.2);for(let i=0;i<n&&bluL.length<16;i++){const e=Math.random()<.5;bluL.push({x:e?(Math.random()<.5?Math.random()*.16:1-Math.random()*.16):Math.random(),y:e?Math.random():Math.random()<.5?Math.random()*.12:.86+Math.random()*.14,r:14+Math.random()*34,d:20+Math.random()*90,t:0,s:Math.random()*99})}}
function gemetzel(x,y,n=1,vx=0,col){const w=WU();if(BOT)return;if(w){w.blut(x,y,10+n*7,vx?Math.atan2(260,vx):Math.PI/2,vx?2.2:6.3,430+n*60);w.truemmer({x,y,n:Math.min(12,1+n*2),art:['fleisch','knochen','fleisch2','auge','rippe','darm','zahn'],vx:vx*.7,vy:330,st:300,g:19+Math.min(16,n*2),life:3.4})}blood(x,y,Math.min(18,4+n*2));if(RUN&&!rGap(x))stains.push({x,w:14+n*4+Math.random()*16,s:Math.random()})}
// die eigene oder eine fremde Figur wird zerlegt
function zerlegt(x,y,ci){const w=WU(),col=PAL[((ci|0)%12+12)%12];if(!w)return;w.blut(x,y+22,46,Math.PI/2,4.6,820);w.truemmer({x,y:y+24,n:5,art:['arm','farbe','arm','farbe'],col,vy:520,st:430,g:27,life:5});w.truemmer({x,y:y+24,n:10,art:['fleisch','darm','rippe','fleisch2','knochen','auge'],vy:480,st:430,g:24,life:5});ton('matsch',1.5);ton('knochen',1.2);if(RUN)gibs.push({x,y:y+34,vx:(Math.random()-.4)*420,vy:560+Math.random()*200,rot:0,vr:(Math.random()-.5)*16,ci:((ci|0)%12+12)%12,t:0})}
// ── Mauern, Kisten, Häuser: durchrennen oder zerschlagen
const WKN={mauer:[34,126],kisten:[74,104],haus:[132,150],glas:[12,132]};
Object.assign(DEATHS,{boss:['ZERMALMT','wird vom Endgegner zermalmt'],horde:['ZERFLEISCHT','wird von der Horde zerfleischt']});
function bruWall(k,c,x,u,v,box,lim){const[w,h]=WKN[k];if(x+w+30>lim)return 0;c.wall.push({x:x+8,w,h,k,b:c.hb,s:u,q:0});if(k!=='glas')box(x+8+w/2,h+44);return w+34}
function wallHit(c,q,dir,kraft){if(q.q)return;q.q=1;q.t=now;const x=q.x+q.w/2,w=WU(),b=q.b;if(BOT)return;
  const A={mauer:['ziegel','ziegel','stein'],kisten:['holz','splitter','holz'],haus:['ziegel','holz','ziegel','glas','splitter'],glas:['glas']}[q.k],n={mauer:20,kisten:15,haus:38,glas:14}[q.k];
  if(w){w.truemmer({x,y:b+q.h/2,n,art:A,w:q.w,h:q.h,vx:dir*(260+kraft*260),vy:300,st:330,g:q.k==='glas'?20:27,life:5.5});w.rauch(x,b+q.h*.4,q.k==='haus'?16:8,200);w.funken(x,b+q.h*.5,10,dir>0?.4:2.7,1.6);w.welle(x,b,150,500)}
  else for(let i=0;i<12;i++)P({k:'conf',x,y:b+q.h*Math.random(),vx:dir*Math.random()*400,vy:150+Math.random()*300,g:1300,life:.9,size:9,rot:0,vr:9,col:q.k==='kisten'?'#b0713a':'#c8553a'});
  if(q.k==='haus')for(let i=0;i<3;i++){gemetzel(x+(i-1)*34,b+40,2,dir*260)}
  ton(q.k==='kisten'?'holz':q.k==='glas'?'metall':'mauer',q.k==='haus'?1.6:1.2,q.k==='glas'?2.2:1);shake=Math.max(shake,q.k==='haus'?22:13);hau(q.k==='haus'?90:50,q.k==='haus'?.07:.045);buzz(q.k==='haus'?90:45);ftext(x,b+q.h+20,pick(q.k==='haus'?['ABRISS!','HAUS WEG!','KEINER DAHEIM!']:['KRACH!','DURCHBRUCH!','ZERSCHMETTERT!']),q.k==='haus'?30:22);brZahl(q.k==='haus'?3:1)}
function drawWall(q,X,Y){if(q.q)return;const x=X(q.x),y=Y(q.b);if(x>RW+60||x+q.w<-60)return;ctx.save();ctx.translate(x,y);ctx.lineWidth=3;ctx.strokeStyle='#000';ctx.lineJoin='round';const w=q.w,h=q.h;
  const zg=(x0,y0,ww,hh,c1,c2)=>{ctx.fillStyle=c2;ctx.fillRect(x0,y0,ww,hh);for(let r=0,yy=y0+hh-14;yy>y0-14;yy-=14,r++)for(let xx=x0-(r%2)*13;xx<x0+ww;xx+=26){const a=Math.max(x0,xx+1),b=Math.min(x0+ww,xx+25);if(b>a){ctx.fillStyle=hash(r*31+xx+(q.s*99|0))>.75?'#e58a62':c1;ctx.fillRect(a,Math.max(y0,yy+1),b-a,12-(yy+1<y0?y0-yy-1:0))}}ctx.strokeRect(x0,y0,ww,hh)};
  if(q.k==='mauer'){zg(0,-h,w,h,'#c8553a','#5e2417');ctx.fillStyle='#8d95a8';rr(ctx,-6,-h-9,w+12,13,4);ctx.fill();ctx.stroke();ctx.strokeStyle='rgba(0,0,0,.6)';ctx.lineWidth=2.4;ctx.beginPath();ctx.moveTo(8,-h+14);ctx.lineTo(18,-h+40);ctx.lineTo(10,-h+58);ctx.lineTo(24,-h+84);ctx.stroke()}
  else if(q.k==='kisten'){const ks=(a,b,s)=>{ctx.fillStyle='#c98a48';ctx.fillRect(a,b,s,s);ctx.fillStyle='#e6ad68';ctx.fillRect(a+4,b+4,s-8,7);ctx.strokeStyle='#7a4a20';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(a+6,b+6);ctx.lineTo(a+s-6,b+s-6);ctx.moveTo(a+s-6,b+6);ctx.lineTo(a+6,b+s-6);ctx.stroke();ctx.lineWidth=3;ctx.strokeStyle='#000';ctx.strokeRect(a,b,s,s)};ks(-4,-39,39);ks(36,-39,39);ks(16,-76,37);ks(22,-104,27)}
  else if(q.k==='glas'){ctx.fillStyle='rgba(170,235,255,.5)';ctx.fillRect(0,-h,w,h);ctx.fillStyle='rgba(255,255,255,.8)';ctx.fillRect(2.5,-h+8,2.5,h-20);ctx.strokeRect(0,-h,w,h);ctx.fillStyle='#5b6478';ctx.fillRect(-5,-h-7,w+10,8);ctx.strokeRect(-5,-h-7,w+10,8)}
  else{zg(6,-96,w-12,96,'#e0b27a','#8f6238');ctx.fillStyle='#b5283a';ctx.beginPath();ctx.moveTo(-10,-92);ctx.lineTo(w/2,-h-6);ctx.lineTo(w+10,-92);ctx.closePath();ctx.fill();ctx.stroke();ctx.strokeStyle='rgba(0,0,0,.3)';for(let i=1;i<4;i++){ctx.beginPath();ctx.moveTo(-10+i*17,-92);ctx.lineTo(w/2+(i-2)*5,-h+4+i*9);ctx.stroke()}ctx.strokeStyle='#000';ctx.fillStyle='#5a3418';rr(ctx,w/2-13,-44,26,44,3);ctx.fill();ctx.stroke();for(const a of[18,w-42]){const on=Math.sin(now*5+q.s*9+a)>-.6;ctx.fillStyle=on?'#ffe27a':'#7a6a3a';ctx.fillRect(a,-76,24,22);ctx.strokeRect(a,-76,24,22);ctx.fillStyle='#000';if(on){ctx.beginPath();ctx.arc(a+12,-60+Math.sin(now*9+a)*2,6,Math.PI,0);ctx.fill();ctx.fillStyle='#fff';ctx.fillRect(a+8,-65,2.6,2.6);ctx.fillRect(a+13,-65,2.6,2.6)}}ctx.fillStyle='#7a3a2a';ctx.fillRect(w-36,-h+4,15,30);ctx.strokeRect(w-36,-h+4,15,30)}
  ctx.restore()}
// ── Zähler: viele Treffer hintereinander laden die Wut auf
function brZahl(n){if(BOT)return;if(now-brKT>2.6)brK=0;brKT=now;const a=brK;brK+=n;for(const[z,t]of[[5,'BLUTBAD!'],[12,'GEMETZEL!'],[22,'MASSAKER!!!'],[36,'APOKALYPSE!!!']])if(a<z&&brK>=z){ftext(me.x+(RUN?70:0),me.y+130,t,26+z*.4);shake=Math.max(shake,16);hau(80,.06);schirmBlut(4)}
  me.brW=(me.brW||0)+n;if(me.brW>=22&&!has(me,'wut')){me.brW=0;me.e.wut=6;me.e.stun=0;ftext(me.x,me.y+90,'BLUTRAUSCH!',36);SFX.zap();ton('bruell',1.2,1.5);shake=22;addFeed((me.name||'Du')+' IST IM BLUTRAUSCH!');Net.send({t:'item',k:'wut',self:1})}}
// ── Horde: kleine Fressmonster, gelenkt von Yuka
const HK=[['#7bd84a','#3f8a22'],['#b58cff','#6a45b8'],['#ff9a4a','#b8541a'],['#ff6f86','#a82440']];
const hTot=(m,vx,how)=>{const w=WU();if(!w)return;w.horde.weg(m);gemetzel(m.x,m.y+14,1.4,vx);ton('matsch',.9,1.3);if(Math.random()<.4)ton('quiek',.8);brZahl(1);if(how)P({k:'text',x:m.x,y:m.y+40,vy:120,life:.6,txt:pick(POW),size:14})};
function hordeRuf(n,fly){const w=WU();if(!w)return;const p=me;ton('bruell',1.1);shake=Math.max(shake,10);buzz([60,40,60]);ftext(p.x+(RUN?90:0),p.y+150,fly?'FLATTER-HORDE!':'HORDE!',38);addFeed(fly?'Eine Flatter-Horde greift an!':'Eine HORDE stürmt auf dich zu!');
  for(let i=0;i<n;i++){const k=Math.random()*4|0,sz=.8+Math.random()*.5;if(fly){const s=Math.random()<.5?-1:1;w.horde.rufen({fly:1,k,sz:sz*.9,x:p.x+s*(180+Math.random()*160),y:p.y+260+Math.random()*320,sp:250+Math.random()*120})}
    else{const h=i%5===4,x=h?p.x-RW*.24-60-Math.random()*200:p.x+RW*.8+30+i*17+Math.random()*50;if(x<rWall+60)continue;w.horde.rufen({k,sz,x,y:rH(x)+Math.random()*40,sp:h?300+Math.random()*50:90+Math.random()*110})}}
  if(!brHint){brHint=1;ftext(p.x+(RUN?90:0),p.y+112,'SCHLAG SIE WEG!',20)}}
function bruTick(dt){if(BOT||!MIX){brWk=0;return}const w=WU();if(!w)return;const p=me,ok=playing&&!p.out&&!(RUN&&p.rsT>0)&&!waitGo&&now>=roundStart&&!p.mxl;
  if(!RUN&&ok){const s=mxCur.i;for(const[k,y]of[[1,1300],[2,3100]])if(!(hT.has(s*10+k))&&p.y>y&&p.y<y+500){hT.add(s*10+k);hordeRuf(Math.min(16,8+s),1)}}
  w.horde.lenken(dt,p.x+(RUN?6:0),p.y+22);let cl=0;
  for(let i=w.horde.mobs.length-1;i>=0;i--){const m=w.horde.mobs[i];if(!m)continue;m.t+=dt;if(m.cl){if(!ok){m.cl=0;m.v.position.x=m.x;m.v.position.y=m.y;continue}cl++;m.x=p.x+m.ox;m.y=p.y+m.oy;if(Math.random()<dt*3){ton('biss',.8);w.blut(m.x,m.y+8,3,Math.PI/2,4,240)}continue}
    if(!m.fly){const g=rH(m.x),gp=rGap(m.x);m.vy-=1700*dt;m.y+=m.vy*dt;if(!gp&&m.y<=g&&m.y>g-70){m.y=g;m.vy=rGap(m.x+Math.sign(m.vx)*46)?520:100+Math.random()*90}else if(!gp&&m.y<g-70&&rH(m.x)>m.y+60&&m.vy>-900){m.y=g;m.vy=200}if(m.y<g-260||m.x<p.x-560||m.t>16){w.horde.weg(m);continue}
      for(const c of[rChunk(Math.max(0,Math.floor(m.x/600)))])for(const q of c.spk)if(Math.abs(q-m.x)<9&&m.y<c.hb+12){hTot(m,0);break}}
    else if(m.t>11||m.y<camY-300){w.horde.weg(m);continue}
    if(!ok)continue;const dx=RUN?m.x-p.x:wdx(m.x,p.x),dy=m.y+12*m.sz-(p.y+20);if(Math.abs(dx)>26||Math.abs(dy)>34)continue;
    if(wut()||has(p,'shield')||p.dash>0||has(p,'kick')){hTot(m,(Math.sign(dx)||1)*520,1);shake=Math.max(shake,7);continue}
    if(p.vy<-60&&dy<-8){hTot(m,0,1);p.vy=RUN?470:JUMP*1.05;p.jumps=1;p.sq=.45;SFX.stomp();hau(30,.03);continue}
    if((p.spT||0)>now||(p.hoT||0)>now||cl>=6)continue;m.cl=1;m.v.velocity.set(0,0,0);m.ox=clamp(dx,-20,20)||8;m.oy=clamp(m.y-p.y,2,34);ton('biss',1.2);cl++;shake=Math.max(shake,5);buzz(20)}
  p.hoN=cl;if(cl){bBite=Math.min(1.05,bBite+cl*.075*dt);if(now-(p.hoF||0)>1.3){p.hoF=now;ftext(p.x,p.y+92,'SCHLAGEN!',22)}redF=Math.max(redF,.06+bBite*.2);if(bBite>=1){bBite=0;if(RUN)runDie('horde');else{gemetzel(p.x,p.y+20,5,0);p.vy=-600;p.e.ghost=.8;p.e.stun=.6;p.hoT=now+2;shake=20;schirmBlut(6);ftext(p.x,p.y+100,'ZERFLEISCHT!',30);ton('matsch',1.6)}hordeAb(1)}}else bBite=Math.max(0,bBite-dt*.12)}
function hordeAb(alle){const w=WU();if(!w)return;for(let i=w.horde.mobs.length-1;i>=0;i--){const m=w.horde.mobs[i];if(m.cl){hTot(m,(Math.random()-.5)*600);if(!alle)return}}}
const hT=new Set(),hSp=[];
function hBild(k,fly){const id=k*2+(fly?1:0);if(hSp[id])return hSp[id];const c0=document.createElement('canvas');c0.width=c0.height=132;const c=c0.getContext('2d'),[a,b]=HK[k];c.translate(66,100);c.scale(2,2);c.lineWidth=2.6;c.strokeStyle='#000';c.lineJoin=c.lineCap='round';
  if(!fly){c.fillStyle=b;for(const s of[-1,1]){c.beginPath();c.ellipse(s*8,-1,6,4,0,0,TAU);c.fill();c.stroke()}}
  c.beginPath();if(k===0){c.moveTo(-17,-3);c.quadraticCurveTo(-20,-28,0,-30);c.quadraticCurveTo(20,-28,17,-3)}else if(k===1){c.moveTo(-16,-3);c.lineTo(-19,-27);c.lineTo(-9,-22);c.lineTo(0,-31);c.lineTo(9,-22);c.lineTo(19,-27);c.lineTo(16,-3)}else if(k===2){for(let i=0;i<=12;i++){const t=Math.PI+i*Math.PI/12,r=i%2?17:21;c.lineTo(Math.cos(t)*r,-9+Math.sin(t)*r)}c.lineTo(16,-3);c.lineTo(-16,-3)}else{c.ellipse(0,-14,18,15,0,0,TAU)}c.closePath();c.fillStyle=a;c.fill();c.stroke();
  c.fillStyle='rgba(255,255,255,.35)';c.beginPath();c.ellipse(-7,-24,5,2.4,-.5,0,TAU);c.fill();
  c.fillStyle='#3a0410';c.beginPath();c.moveTo(-13,-13);c.quadraticCurveTo(0,-9,13,-13);c.quadraticCurveTo(11,0,0,0);c.quadraticCurveTo(-11,0,-13,-13);c.fill();c.lineWidth=2;c.stroke();c.fillStyle='#fffbe8';for(let i=0;i<5;i++){c.beginPath();c.moveTo(-11+i*4.6,-12);c.lineTo(-8.8+i*4.6,-5.5);c.lineTo(-6.6+i*4.6,-11.4);c.fill()}for(let i=0;i<4;i++){c.beginPath();c.moveTo(-8+i*4.4,-1.4);c.lineTo(-6+i*4.4,-6);c.lineTo(-4+i*4.4,-1);c.fill()}
  c.fillStyle='#c3001e';c.beginPath();c.ellipse(5,-1,3,1.6,0,0,TAU);c.fill();c.fillRect(4,-1,2.2,6);
  for(const s of k===3?[0]:[-6.5,6.5]){const r=k===3?7.5:5;c.fillStyle='#fff';c.beginPath();c.arc(s,-19,r,0,TAU);c.fill();c.stroke();c.fillStyle='#d3001f';c.beginPath();c.arc(s-1.4,-18.4,r*.5,0,TAU);c.fill();c.fillStyle='#000';c.beginPath();c.arc(s-1.6,-18.4,r*.24,0,TAU);c.fill()}
  c.lineWidth=2.8;c.beginPath();c.moveTo(-13,-27);c.lineTo(-2,-22);c.moveTo(13,-27);c.lineTo(2,-22);c.stroke();return hSp[id]=c0}
function drawHorde(X,Y){const w=WU();if(!w||!w.horde.mobs.length)return;for(const m of w.horde.mobs){for(const off of RUN?[0]:[0,-W,W]){const x=X(m.x)+off,y=Y(m.y);if(x<-60||x>(RUN?RW:W)+60||y<-80||y>(RUN?RH:H)+80)continue;const s=m.sz,d=m.cl?(m.ox>0?1:-1):m.vx>0?-1:1,hp=Math.sin((now+m.sp)*(m.cl?26:17))*.12;ctx.save();ctx.translate(x,y);
    if(m.fly){const f=Math.sin(now*24+m.sp);ctx.fillStyle=HK[m.k][1];ctx.strokeStyle='#000';ctx.lineWidth=2.6;for(const q of[-1,1]){ctx.beginPath();ctx.moveTo(q*10*s,-14*s);ctx.quadraticCurveTo(q*30*s,(-34-f*14)*s,q*40*s,(-12-f*20)*s);ctx.quadraticCurveTo(q*26*s,(-10-f*4)*s,q*10*s,-6*s);ctx.closePath();ctx.fill();ctx.stroke()}}
    if(m.cl)ctx.rotate(m.ox>0?-.5:.5);else if(!m.fly)ctx.rotate(clamp(m.vy*.0006,-.4,.4)*-d);ctx.scale(d*s*(1+hp),s*(1-hp));ctx.drawImage(hBild(m.k,m.fly),-33,-50,66,66);ctx.restore()}}}
// ── Endgegner am Ende jeder Laufstrecke. Bewegung hängt nur an der gemeinsamen Uhr, so ist er bei allen gleich.
const BOSS=[['FLEISCHKLOPS',10],['KNOCHENKÖNIG',12],['SCHLINGMAUL',14],['HÖLLENHACKER',16],['DER ZERMALMER',22]],boM=new Map(),BC=3.3,B0=560,B1=130;
const boGet=sg=>{let b=boM.get(sg);if(!b){const j=(sg>>1)%5,hp=BOSS[j][1]+(sg>9?6:0);b={sg,j,hp,max:hp,t:0,hit:-9,dead:0,w:0};boM.set(sg,b)}return b},boOn=()=>MIX&&RUN?boGet(mxCur.i):null,boLive=()=>{const b=boOn();return b&&!b.dead?b:null};
const boX=(b,k)=>RL.len-B0+70+hash(k*31+b.sg*977+(round|0)*7)*(B0-B1-140),boArt=(b,k)=>hash(k*53+b.sg*331)*3|0;
// Lage: [x, Höhe über Boden, Phase 0 gehen 1 ausholen 2 einschlagen 3 erschöpft, u, k, Art]
function boP(b){const k=Math.floor(T/BC),u=T/BC-k,a=boX(b,k-1),z=boX(b,k),art=boArt(b,k);let x=z,y=0,f=3;if(u<.4){const q=u/.4;x=lerp(a,z,q*q*(3-2*q));f=0}else if(u<.56){f=1;if(art===1)y=Math.sin((u-.4)/.16*Math.PI*.5)*230}else if(u<.62){f=2;if(art===1)y=230*(1-(u-.56)/.06)}return[x,y,f,u,k,art]}
const boH=f=>f===3?150:206;
function boNx(nx,p){const b=boLive();if(!b)return nx;const l=RL.len-B1+70;if(nx>RL.len-B0-60&&!p.boIn){p.boIn=1;p.boT=now;p.bd=1;if(!BOT){const n=BOSS[b.j][0];boBan=[n,now];ton('bruell',1.6,.8);shake=24;hau(120,.08);buzz([100,60,200]);addFeed('ENDGEGNER: '+n)}}
  if(!p.boIn)return nx;if(nx>l){p.bd=-1;return l}if(nx<RL.len-B0-60){p.bd=1;return Math.max(nx,RL.len-B0-60)}return nx}
let boBan=null,boF=null;
function boHit(sg,d,by,lokal){const b=boGet(sg);if(b.dead)return;const v=b.hp;b.hp=Math.max(0,b.hp-d);b.hit=now;const da=RUN&&mxCur&&mxCur.i===sg&&!BOT;
  if(da){const[x,y,f]=boP(b),gx=x,gy=rH(x)+y+boH(f)*.55,w=WU(),dir=Math.sign(gx-me.x)||1;if(w){w.blut(gx-dir*50,gy,lokal?26:10,dir>0?2.6:.5,1.9,760);if(lokal){w.truemmer({x:gx-dir*46,y:gy,n:3+d*2,art:b.j===1?['knochen','rippe','knochen','zahn']:b.j===4||b.j===3?['metall','fleisch','metall','knochen']:['fleisch','fleisch2','darm','zahn'],vx:-dir*260,vy:380,st:260,g:28,life:4.5});w.funken(gx-dir*50,gy,12)}}
    if(lokal){ton('schlag',1.5);ton(b.j===1?'knochen':'matsch',1.3,.8);shake=Math.max(shake,14);hau(75,.055);buzz(50);ftext(gx-dir*40,gy+90,d>1?'VOLLTREFFER! −'+d:pick(POW),d>1?26:20)}
    for(const z of[.66,.33])if(v/b.max>z&&b.hp/b.max<=z&&b.hp>0){b.w++;if(w)w.truemmer({x:gx,y:gy+40,n:14,art:b.j===1?['knochen','rippe','zahn']:['fleisch','knochen','darm','metall'],vy:520,st:420,g:32,life:5});ton('bruell',1.5,1.1);shake=26;schirmBlut(5);ftext(gx,gy+130,pick(['DAS TUT WEH!','ER BLUTET!','WEITER SO!']),24)}}
  if(b.hp<=0){b.dead=now||1;if(by)addFeed(by+' zerfetzt '+BOSS[b.j][0]+'!');if(RUN&&mxCur&&mxCur.i===sg){me.boIn=0;me.bd=1;rWall=Math.min(rWall,RL.len-1000)}
    if(da){const[x,y]=boP(b);boF={x,y:rH(x)+y,t:0,n:0};ton('boss',2);SFX.boom();shake=40;flash=.35;hau(420,.14);buzz([200,60,300]);schirmBlut(14);ftext(x,rH(x)+250,'ZERFETZT!',46);brZahl(6);const w=WU();if(w){w.feuer(x,rH(x)+100,26,520);w.blut(x,rH(x)+110,110,Math.PI/2,6.3,1150);w.truemmer({x,y:rH(x)+110,n:44,art:['fleisch','knochen','fleisch2','rippe','darm','auge','schaedel','zahn','metall'],w:120,h:150,vy:640,st:720,g:38,life:7});w.welle(x,rH(x),420,1300)}for(let i=0;i<14;i++)stains.push({x:x+(Math.random()-.5)*380,w:26+Math.random()*46,s:Math.random()})}}}
function boSchlag(b,d){boHit(b.sg,d,me.name||'Du',1);Net.send({t:'bh',sg:b.sg,d})}
// eigener Schritt gegen den Endgegner; true = gestorben
function boStep(p,py,dt){const b=boLive();if(!b||!p.boIn)return false;rWall=Math.min(rWall,RL.len-1000);const[x,y,f,u,k,art]=boP(b),g=rH(x),dx=p.x-x,h=boH(f);
  if(BOT){p.boB=(p.boB||now+1.4);if(now>p.boB){p.boB=now+2.6-BOT.s*1.5+Math.random();Net.send({t:'bh',sg:b.sg,d:1});boHit(b.sg,1,p.name)}return false}
  const safe=has(p,'shield')||wut()||(p.spT||0)>now;
  if(wut()&&Math.abs(dx)<100&&(p.boW||0)<now){p.boW=now+.35;boSchlag(b,1)}
  if(p.vy<0&&Math.abs(dx)<74&&py>=g+y+h-6&&p.y<=g+y+h+4&&(p.boJ||0)<now){p.boJ=now+.4;p.vy=820;p.jumps=1;p.sq=.6;SFX.stomp();boSchlag(b,f===3?3:2);return false}
  if(f===2&&!safe&&Math.abs(dx)<78&&p.y<g+y+h*.6&&art===1){runDie('boss');return true}
  if(u>.6&&u<.94&&!safe&&art!==2){const r=60+(u-.6)*BC*400;if(Math.abs(Math.abs(dx)-r)<17&&p.y<rH(p.x)+20){runDie('boss');return true}}
  if(art===2&&u>.6&&u<.72&&!safe)for(let i=0;i<4;i++){if(Math.abs(p.x-boK(b,k,i))<25&&p.y<rH(p.x)+46){runDie('boss');return true}}
  if(!safe&&f!==2&&Math.abs(dx)<56&&p.y<g+y+h-24&&(p.boC||0)<now){p.boC=now+.5;p.bd=Math.sign(dx)||-1;p.vy=Math.max(p.vy,330);p.jumps=1;p.dash=.22;shake=Math.max(shake,10);ton('schlag',.9);w8(p)}
  return false}
const w8=p=>{const w=WU();if(w)w.blut(p.x,p.y+24,8,Math.PI/2,5,360)},boK=(b,k,i)=>RL.len-B0-20+((i+.15+hash(k*17+i*7+b.sg)*.7)/4)*(B0-B1+60);
// ── Faustschlag in RENN!-Strecken: alles davor geht kaputt
function bruPunch(){if(!MIX||BOT)return;const p=me,w=WU();let n=0;const st=has(p,'wut')?1.5:1;
  if(RUN){const f=(p.boIn&&p.bd<0)?-1:1,ci=Math.floor(p.x/600),near=(x,r=126)=>{const d=(x-p.x)*f;return d>-34&&d<r*st};
    for(let i=Math.max(0,ci-1);i<=ci+1;i++){const c=rChunk(i),hoch=p.y<c.hb+170;if(!hoch)continue;
      for(const q of c.wall)if(!q.q&&q.x-p.x<130*st&&q.x+q.w>p.x-20){wallHit(c,q,f,1);n+=2}
      const weg=(L,X,Yo,art,t)=>{for(let j=L.length-1;j>=0;j--){const x=X(L[j]);if(!near(x))continue;L.splice(j,1);n++;if(w){w.truemmer({x,y:c.hb+Yo,n:8,art,vx:f*340,vy:360,st:280,g:25,life:4});w.funken(x,c.hb+Yo,16,f>0?.6:2.5,1.8)}ton(t,1.2)}};
      weg(c.spk,q=>q,14,['metall','splitter'],'metall');weg(c.saws,q=>q.x,40,['metall','metall','stein'],'metall');weg(c.crush,q=>q.x,90,['stein','metall','stein'],'mauer');weg(c.pend,q=>q.x,60,['metall','holz'],'metall');weg(c.flam,q=>q.x,16,['metall','stein'],'metall');weg(c.tropf,q=>q.x,60,['stein'],'mauer');
      for(let j=c.hand.length-1;j>=0;j--)if(near(c.hand[j].x)){gemetzel(c.hand[j].x,c.hb+24,2,f*400);c.hand.splice(j,1);n++;ton('matsch')}
      for(const en of c.en){if((rsq.get(en.id)||0)>now)continue;const[ex,ey]=enPos(en);if(near(ex)&&Math.abs(ey-p.y)<130){rsq.set(en.id,now+11.3);Net.send({t:'es',i:en.id});gemetzel(ex,ey+12,3,f*560);ton('matsch',1.2);n++;brZahl(1)}}}
    for(let k=rFass.length-1;k>=0;k--)if(near(rFass[k].x,150)){const b=rFass.splice(k,1)[0];if(w){w.truemmer({x:b.x,y:b.y+17,n:12,art:['holz','splitter'],vx:f*420,vy:380,st:300,g:26});w.feuer(b.x,b.y+17,10)}SFX.boom();n+=2}
    for(let k=rBalls.length-1;k>=0;k--)if(near(rBalls[k].x,150)&&Math.abs(rBalls[k].y-p.y)<90){const b=rBalls.splice(k,1)[0];if(w){w.feuer(b.x,b.y,14);w.truemmer({x:b.x,y:b.y,n:6,art:['metall'],vx:f*500,vy:300,g:22})}SFX.boom();n+=2}
    const b=boLive();if(b&&p.boIn){const[x,y,ph]=boP(b);if(Math.abs(x-p.x)<128*st&&p.y<rH(x)+y+boH(ph)+30&&p.y>rH(x)+y-60){boSchlag(b,ph===3?2:1);p.dash=0;n++}}
    if(!p.boIn&&n)p.dash=Math.max(p.dash||0,.16)}
  if(w)for(let i=w.horde.mobs.length-1;i>=0;i--){const m=w.horde.mobs[i];if(!m)continue;const dx=RUN?m.x-p.x:wdx(m.x,p.x),dy=m.y-p.y;if(m.cl||Math.hypot(dx,dy*(RUN?.8:1))<(RUN?142:128)*st&&(!RUN||dx>-80)){hTot(m,(Math.sign(dx)||p.face)*(500+Math.random()*300),i%3===0);n++}}
  if(w){const f=p.face;w.funken(p.x+f*40,p.y+24,n?14:5,f>0?.2:2.9,1.5);w.welle(p.x+f*60,p.y+10,130,620)}
  if(n){bBite=Math.max(0,bBite-.25);ton('schlag',1.1+Math.min(.8,n*.12));shake=Math.max(shake,Math.min(20,6+n*2.4));hau(Math.min(90,26+n*11),Math.min(.08,.025+n*.009));if(n>=4){ton('wumms',1);flash=Math.max(flash,.12);schirmBlut(2)}}}
// ── HÜPF!-Strecken: Plattformen halten zwei Landungen aus, bei Wucht zerspringen sie sofort
function bruLand(p,q,vy){if(!MIX||BOT||q.type==='s'||q.type==='l'||q.type==='r'||q.type==='c'||q.row<2)return;q.rs=(q.rs||0)+1;const hart=vy<-1050||has(p,'riese');const w=WU(),x=platX(q,T);if(q.rs<2&&!hart){if(w)w.truemmer({x,y:q.y-6,n:2,art:['stein','splitter'],w:q.w,h:4,vy:-40,st:90,g:13,life:1.6});ton('knochen',.35,.6);return}
  q.rs=0;broken.set(q.id,now+7);ton('mauer',.8,1.3);if(w){w.truemmer({x,y:q.y-6,n:9,art:q.type==='m'?['metall','stein']:['stein','holz','splitter'],w:q.w,h:6,vy:-60,st:200,g:23,life:3});w.rauch(x,q.y-8,3,90)}shake=Math.max(shake,5)}
function drawRiss(q,x,y){if(!q.rs)return;ctx.save();ctx.translate(x,y);ctx.strokeStyle='#000';ctx.lineWidth=2.4;ctx.beginPath();ctx.moveTo(-q.w*.2,0);ctx.lineTo(-q.w*.12,6);ctx.lineTo(-q.w*.2,12);ctx.moveTo(q.w*.05,0);ctx.lineTo(q.w*.12,7);ctx.lineTo(q.w*.04,13);ctx.moveTo(q.w*.3,1);ctx.lineTo(q.w*.24,8);ctx.stroke();ctx.restore()}
// ── Wucht-Ebene zeichnen: Trümmer und Teilchen liegen über den Figuren, unter der Anzeige
let bodK='';function wuDraw(dt){const w=WU();if(!w||!MIX)return;const v=w.view,sl=hitS>0?.12:1;
  if(RUN){v.x=camX;v.w=RW;v.h=RH;v.y=rcy+rGY-RH;const a=Math.max(0,Math.floor(camX/600)-1),z=Math.floor((camX+RW)/600)+1,k=mxCur.i+'r'+a+'_'+z;if(k!==bodK){bodK=k;const L=[];for(let i=a;i<=z;i++){const c=rChunk(i),x0=i*600;let s=x0;const add=(p,q)=>{if(q-p<4)return;if(c.k==='u'){for(let j=0;j<=5;j++){const l=j?x0+20+110*(j-1):x0,r=j<5?x0+20+110*j:x0+600;L.push([k+i+'u'+j,l,rH(l+1),r,rH(l+1),160])}}else L.push([k+i+'f'+p,p,rH(p+.5),q,rH(q-.5),160])};for(const g of c.gaps.slice().sort((p,q)=>p[0]-q[0])){add(s,g[0]);s=Math.max(s,g[1]);if(c.k==='u')break}if(!(c.k==='u'&&c.gaps.length))add(s,x0+600)}w.boden(L)}}
  else{v.x=0;v.w=W;v.h=H;v.y=camY;const a=Math.max(1,Math.floor(camY/ROW)-2),z=Math.floor((camY+H)/ROW)+2,k=mxCur.i+'h'+a+'_'+broken.size;if(k!==bodK){bodK=k;const L=[[mxCur.i+'g',-300,0,W+300,0,200]];for(let r=a;r<=z;r++)for(const q of rowOf(r).list)if(q.type!=='m'&&q.type!=='l'&&q.type!=='r'&&(broken.get(q.id)||0)<now)L.push([mxCur.i+'p'+q.id,q.x0-q.w/2,q.y,q.x0+q.w/2,q.y,13]);w.boden(L)}}
  if(playing&&!me.out&&!(me.rsT>0))w.schieber('ich',me.x,me.y+22,30,42);const b=boLive();if(b&&me.boIn){const[x,y,f]=boP(b);w.schieber('boss',x,rH(x)+y+boH(f)/2,120,boH(f))}
  if(boF&&RUN){boF.t+=dt;if(boF.t<1.5&&boF.t>boF.n*.13){boF.n++;const x=boF.x+(Math.random()-.5)*170,y=boF.y+Math.random()*190;w.feuer(x,y,9,260);w.blut(x,y,16,Math.PI/2,5,640);ton(boF.n%2?'matsch':'wumms',.8);shake=Math.max(shake,14)}else if(boF.t>1.6)boF=null}
  w.schritt(dt*sl);const s=RUN?rSc:DPR*SC,q=Math.min(1,900/Math.max(1,(RUN?RH:H)*s));if(RUN)w.malen(ctx,0,0,RW,RH,RW*s*q,RH*s*q,dt*sl);else w.malen(ctx,0,0,W,H,W*s*q,H*s*q,dt*sl)}
// Blut auf dem Bildschirm, läuft langsam herunter
function bluDraw(dt,w,h){if(!bluL.length)return;ctx.save();for(let i=bluL.length-1;i>=0;i--){const b=bluL[i];b.t+=dt;if(b.t>3.2){bluL.splice(i,1);continue}const a=b.t>2.2?(3.2-b.t):1,x=b.x*w,y=b.y*h,r=b.r*Math.min(1,b.t*14+.3);ctx.globalAlpha=a*.86;ctx.fillStyle=BRED[(b.s|0)%4];ctx.beginPath();{const pt=k=>{const g=(k%14)*TAU/14,q=r*((k%2?.62:.98)+hash(k%14+(b.s*9|0))*.42);return[x+Math.cos(g)*q,y+Math.sin(g)*q]};let a=pt(13),z=pt(0);ctx.moveTo((a[0]+z[0])/2,(a[1]+z[1])/2);for(let k=0;k<14;k++){const p=pt(k),n=pt(k+1);ctx.quadraticCurveTo(p[0],p[1],(p[0]+n[0])/2,(p[1]+n[1])/2)}}ctx.fill();for(let k=0;k<4;k++){const g=hash(k*5+(b.s|0))*TAU,q=r*(1.35+hash(k*3+(b.s|0))*.7);ctx.beginPath();ctx.arc(x+Math.cos(g)*q,y+Math.sin(g)*q,2+hash(k+(b.s|0))*5,0,TAU);ctx.fill()}const l=b.d*Math.min(1,b.t/2);for(const[o,f]of[[-.35,1],[.3,.6]]){rr(ctx,x+o*r-3.5,y,7,Math.max(8,r*.6+l*f),3.5);ctx.fill()}ctx.fillStyle='rgba(255,255,255,.28)';ctx.beginPath();ctx.ellipse(x-r*.25,y-r*.3,r*.22,r*.11,-.5,0,TAU);ctx.fill()}ctx.restore()}
function bruWeg(){const w=WU();if(w&&w.phys)w.leeren();bodK='';bluL.length=0;boF=null;me.boIn=0;me.bd=1;me.boB=0;me.hoN=0;bBite=0}
function bruNeu(){boM.clear();hT.clear();brK=0;me.brW=0;bruWeg()}
// Wackeln aus FastNoiseLite statt Zittern, dazu kurzer Zoom auf die Figur
function bruCam(fx,py,dt){const w=WU();if(shake>.3){if(w&&MIX){const k=shake*1.15;ctx.translate(w.wackel(now,1)*k,w.wackel(now,2)*k);const px=RUN?RW/2:W/2,qy=RUN?RH/2:H/2;ctx.translate(px,qy);ctx.rotate(w.wackel(now,3)*shake*.0016);ctx.translate(-px,-qy)}else ctx.translate((Math.random()-.5)*shake,(Math.random()-.5)*shake);shake*=Math.pow(MIX?.012:.002,dt)}else shake=0;
  if(MIX&&zk>.002&&playing){const x=clamp(fx(me.x),0,RUN?RW:W);ctx.translate(x,py);ctx.scale(1+zk,1+zk);ctx.translate(-x,-py)}}
