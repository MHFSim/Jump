// ───────────────────────── HÜPF! im Farbwelten-Stil (wie vor dem 24. Dezember) ─────────────────────────
// ───── Welten für HÜPF! ───── [Himmel oben, unten, Form fern, Form nah, Boden, Kante, Körper]
const HP=[['#7fd0ff','#e9fbff','#ffffff','#a8e0bd','#1d3a2c','#43d65f','#2f7d4a'],
 ['#0a1138','#2b3f8f','#22347c','#182767','#131c45','#8fb4ff','#4761c9'],
 ['#ff9ecb','#fff0dc','#ffffff','#ffd3e4','#8a3f6a','#ff5fa2','#c93f83'],
 ['#041a26','#0f5a5c','#0c4650','#083540','#0a2b33','#3dffc0','#159b86'],
 ['#ff8f4d','#ffe9ad','#ffd08a','#ffb566','#5a2a18','#ffd23f','#d9622b'],
 ['#0c0322','#3a1268','#2b0d52','#210a40','#1a0838','#d08bff','#7b3fd1']].map(p=>p.map(hex));
const HNAME=['BLUMENWIESE','STERNENNACHT','ZUCKERWATTE','POLARLICHT','WÜSTENSONNE','WELTALL'];
const hWorld=k=>k<6?k:2+(k-2)%4;
const softCloud=(x,y,r)=>{const b=y+r*.62;ctx.beginPath();ctx.arc(x-r*1.1,y,r*.62,Math.PI*.5,Math.PI*1.62);ctx.arc(x-r*.15,y-r*.35,r*.92,Math.PI*1.1,Math.PI*1.9);ctx.arc(x+r*1.05,y,r*.62,Math.PI*1.4,Math.PI*.5);ctx.lineTo(x-r*1.1,b);ctx.closePath();ctx.fill()};
// Spielregeln je Höhe (welche Plattformen wie oft) hängen nicht am Aussehen
const HORD=[0,1,7,2,6,4,3,8,5,9],hGame=k=>HORD[k<10?k:2+(k-2)%8],hVis=y=>MIX?mxCur.hv:hWorld(Math.max(0,Math.floor((y+300)/3000)));
function drawBG(){
  const dz=playing&&!CALM&&has(me,'disco'),yy=playing&&!me.out?me.y:camY+H*.42,dt=Math.min(.05,Math.max(0,now-hLast));hLast=now;
  let k=MIX?mxCur.hv:Math.max(0,Math.floor((yy+300)/3000));if(!playing)k=[0,2,4][Math.floor(Math.max(0,menuY)/2600)%3];if(!MIX&&k<hK&&playing&&(yy+300)>hK*3000-700)k=hK;if(k!==hK){if(playing&&k>hK)hKT=now;hK=k}
  const w=dz?[3,4,5,2][Math.floor(now*2)%4]:hWorld(k),tgt=w%2;night=lerp(night,tgt,dz?.25:.06);
  BG=night>.5?'#000':'#fff';FG=night>.5?'#fff':'#000';
  if(!HC2)HC2=HP[w].map(c=>c.slice());else{const q=Math.min(1,dt*(dz?14:2.6));for(let a=0;a<7;a++)for(let b=0;b<3;b++)HC2[a][b]+=(HP[w][a][b]-HC2[a][b])*q}
  const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,css(HC2[0]));g.addColorStop(1,css(HC2[1]));ctx.fillStyle=g;ctx.fillRect(-20,-20,W+40,H+40);
  const wrapY=(b,par,L)=>((b*L+camY*par)%L+L)%L-120,LL=H+240;ctx.globalAlpha=1;
  // Sterne
  if(night>.05){ctx.fillStyle='#fff';for(let j=0;j<38;j++){const a=hash(j*13+1),b=hash(j*29+3),y=wrapY(b,.05+.05*a,LL),r=.8+a*1.5;ctx.globalAlpha=night*(.25+.75*Math.abs(Math.sin(T*(.6+a*1.6)+j)));ctx.beginPath();if(j%7===0)for(let q=0;q<8;q++){const an=q*TAU/8,l=q%2?r*.8:r*3.2;ctx.lineTo(a*W+Math.cos(an)*l,y+Math.sin(an)*l)}else ctx.arc(a*W,y,r,0,TAU);ctx.fill()}ctx.globalAlpha=1}
  // Großes Motiv je Welt, ruhig und ohne Kontur
  const fit=k=>w===k?1:0;
  if(fit(0)||fit(2)){ctx.fillStyle='rgba(255,255,255,.35)';ctx.beginPath();ctx.arc(W*.8,H*.2,92,0,TAU);ctx.fill();ctx.fillStyle='rgba(255,255,255,.6)';ctx.beginPath();ctx.arc(W*.8,H*.2,60,0,TAU);ctx.fill()}
  else if(fit(1)){const mx=W*.76,my=H*.24,q=ctx.createRadialGradient(mx,my,30,mx,my,170);q.addColorStop(0,'rgba(190,210,255,.4)');q.addColorStop(1,'rgba(190,210,255,0)');ctx.fillStyle=q;ctx.fillRect(mx-170,my-170,340,340);ctx.fillStyle='#e8eeff';ctx.beginPath();ctx.arc(mx,my,46,0,TAU);ctx.fill();ctx.fillStyle='#c3cff2';for(const[a,b,r]of[[-14,-12,9],[15,6,12],[-10,18,6],[12,-22,5]]){ctx.beginPath();ctx.arc(mx+a,my+b,r,0,TAU);ctx.fill()}}
  else if(fit(3)){for(let q=0;q<3;q++){const y0=H*(.16+q*.17);ctx.beginPath();for(let x=-10;x<=W+10;x+=14)ctx.lineTo(x,y0+Math.sin(x*.012+T*.35+q*2)*34+Math.sin(x*.031+T*.5)*10);for(let x=W+10;x>=-10;x-=14)ctx.lineTo(x,y0+130+Math.sin(x*.012+T*.35+q*2+.6)*40);ctx.closePath();const c=[[61,255,192],[80,190,255],[190,110,255]][q],l=ctx.createLinearGradient(0,y0-40,0,y0+150);l.addColorStop(0,css(c,0));l.addColorStop(.3,css(c,.34));l.addColorStop(1,css(c,0));ctx.fillStyle=l;ctx.fill()}}
  else if(fit(4)){for(const[r,a]of[[170,.22],[128,.35],[90,.9]]){ctx.fillStyle=`rgba(255,240,190,${a})`;ctx.beginPath();ctx.arc(W*.5,H*.36,r+Math.sin(T+r)*3,0,TAU);ctx.fill()}}
  else{const px=W*.74,py=H*.25;ctx.save();ctx.translate(px,py);ctx.rotate(-.35);ctx.strokeStyle='#e7b8ff';ctx.globalAlpha=.75;ctx.lineWidth=9;ctx.beginPath();ctx.ellipse(0,0,92,21,0,Math.PI,TAU);ctx.stroke();ctx.globalAlpha=1;const q=ctx.createLinearGradient(-50,-50,50,50);q.addColorStop(0,'#ff8fc0');q.addColorStop(1,'#6a2bbd');ctx.fillStyle=q;ctx.beginPath();ctx.arc(0,0,54,0,TAU);ctx.fill();ctx.save();ctx.clip();ctx.fillStyle='rgba(255,255,255,.16)';ctx.fillRect(-60,-26,120,9);ctx.fillRect(-60,4,120,14);ctx.restore();ctx.globalAlpha=.9;ctx.beginPath();ctx.ellipse(0,0,92,21,0,0,Math.PI);ctx.stroke();ctx.restore();
    const f=(T*.22)%1;if(f<.16){const z=f/.16,sx=W*(1.1-z*1.3),y=H*(.08+z*.3);ctx.strokeStyle='#fff';ctx.globalAlpha=1-z;ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(sx,y);ctx.lineTo(sx+60,y-24);ctx.stroke();ctx.globalAlpha=1}}
  // weiche Wolken in zwei Ebenen
  for(const[n,par,c,al,sz]of[[4,.1,2,night>.5?.75:.5,34],[3,.24,3,night>.5?.8:.55,50]]){ctx.fillStyle=css(HC2[c]);ctx.globalAlpha=al;for(let j=0;j<n;j++){const a=hash(j*17+n),b=(j+hash(j*23+n)*.6)/n,x=((a*W*1.6+T*(4+j*2))%(W+260))-130;softCloud(x,wrapY(b,par,LL),sz*(.7+a*.7))}}ctx.globalAlpha=1;
  // Hügel am Start
  {const hy=H+camY*.45+30;if((k<2||MIX)&&camY<2600){for(const[amp,o,c,par]of[[150,0,.72,.3],[84,2,1,.5]]){const y0=H-70+Math.max(0,camY+90)*par;if(y0-amp-60>H)continue;ctx.fillStyle=css(c===1?mixc(HC2[3],HC2[6],.35):HC2[3]);ctx.beginPath();ctx.moveTo(-10,H+40);for(let x=-10;x<=W+12;x+=12)ctx.lineTo(x,y0-amp*.55-Math.sin(x*.012+o)*amp*.35-Math.sin(x*.031+o*3)*amp*.12);ctx.lineTo(W+12,H+40);ctx.fill();
      if(c===1)for(let t=0;t<5;t++){const x=30+t*92+hash(t)*30,y=y0-amp*.55-Math.sin(x*.012+o)*amp*.35-Math.sin(x*.031+o*3)*amp*.12;ctx.fillRect(x-4,y-34,8,40);for(const[a,b,r]of[[0,50,22],[-15,36,15],[15,36,15]]){ctx.beginPath();ctx.arc(x+a,y-b,r,0,TAU);ctx.fill()}}}}}
  // ganz selten fliegt etwas vorbei
  const base=Math.floor(camY*.3/260);
  for(let i=base-1;i<base+Math.ceil(H/260)+2;i++){if(i<2||hash(i*31+7)>.1)continue;const hx=hash(i*17+5),dir=i%2?1:-1,y=H-(i*260+hash(i)*120-camY*.3),
      k=Math.floor(hash(i*53+11)*BGO.length),cx=wrap(hx*W+T*(26+hx*30)*dir),cy=y+60+Math.sin(T*1.1+i)*12,sc=1.1+hash(i*3)*.6;
    for(const off of[0,-W,W]){const xx=cx+off;if(xx<-90||xx>W+90)continue;ctx.save();ctx.translate(xx,cy);ctx.scale(sc,sc);ctx.rotate(Math.sin(T*.5+i)*.22);ctx.globalAlpha=.45;ctx.lineWidth=2.2;ctx.strokeStyle=FG;ctx.lineJoin=ctx.lineCap='round';BGO[k](ctx,T+i*3,dir);ctx.restore()}}
  ctx.globalAlpha=1;
  // Höhenmarken
  ctx.font='800 11px system-ui';ctx.textAlign='left';ctx.fillStyle=FG;
  const m0=Math.floor(camY/1000)*1000;for(let m=Math.max(1000,m0);m<camY+H+100;m+=1000){const y=sy(m);ctx.globalAlpha=.35;ctx.setLineDash([4,8]);ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(W,y);ctx.stroke();ctx.setLineDash([]);ctx.fillText((MIX?Math.round((m+mxCur.p0)/10):m/10)+' m',6,y-5)}
  ctx.globalAlpha=1;
  // Boden
  const gy=sy(0);if(gy<H+20){ctx.fillStyle=css(HC2[4]);ctx.fillRect(-20,gy,W+40,H-gy+20);ctx.fillStyle='rgba(255,255,255,.08)';for(let j=0;j<12;j++){ctx.beginPath();ctx.ellipse(hash(j*3)*W,gy+32+hash(j*7)*80,8+hash(j)*12,5+hash(j*5)*6,hash(j)*3,0,TAU);ctx.fill()}
    ctx.fillStyle='rgba(0,0,0,.3)';ctx.fillRect(-20,gy+10,W+40,6);ctx.fillStyle=css(HC2[5]);ctx.fillRect(-20,gy,W+40,11);ctx.fillStyle='rgba(255,255,255,.45)';ctx.fillRect(-20,gy,W+40,4);ctx.fillStyle='#000';ctx.fillRect(-20,gy-1.5,W+40,3);
    for(let j=0;j<9;j++){const x=20+j*48+hash(j*9)*20,h=16+hash(j*4)*10,sw=Math.sin(T*2+j)*3;ctx.strokeStyle='#1f8a3f';ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(x,gy);ctx.quadraticCurveTo(x+sw*.4,gy-h/2,x+sw,gy-h);ctx.stroke();ctx.fillStyle=['#ff5fa2','#ffe600','#fff','#b14cff'][j%4];ctx.strokeStyle='#000';ctx.lineWidth=1.2;for(let q=0;q<5;q++){const a=q*TAU/5;ctx.beginPath();ctx.arc(x+sw+Math.cos(a)*4,gy-h+Math.sin(a)*4,3.2,0,TAU);ctx.fill();ctx.stroke()}ctx.fillStyle='#ff9500';ctx.beginPath();ctx.arc(x+sw,gy-h,2.8,0,TAU);ctx.fill()}
    ctx.strokeStyle='#1f8a3f';ctx.lineWidth=2.5;for(let x=8;x<W;x+=14){const h=6+hash(x)*8+Math.sin(T*3+x)*2;ctx.beginPath();ctx.moveTo(x,gy);ctx.quadraticCurveTo(x+Math.sin(T*2+x)*3,gy-h/2,x+Math.sin(T*2+x)*5,gy-h);ctx.stroke()}}
}
function drawPlat(q){if(playing&&has(me,'blind')||MIX&&q.y>mxCur.len-34)return;
  const y=sy(q.y)+q.dip*5+(qk?Math.sin(now*47+q.id)*4:0),w=q.w,br=(broken.get(q.id)||0)-now,ty=q.type,c=ctx;if(y<-70||y>H+60&&ty!=='r')return;let al=1;
  if(br>0){if(br<.6)al=1-br/.6;else return}
  if(ty==='b'){const p=bPh(q);al*=p<2?1:p<2.5?(Math.floor(p*16)%2?.75:.35):p<3.4?.1:.1+(p-3.4)*2}
  const x0=platX(q,T);
  for(const off of[0,-W,W]){const x=x0+off;if(x<-w||x>W+w)continue;c.globalAlpha=al;c.lineWidth=3;c.strokeStyle='#000';
    // Körper: Schatten, zwei Farben, Glanz; fn malt das Muster hinein
    const bw=(a,b,fn)=>{c.globalAlpha=al*.22;c.fillStyle='#000';rr(c,x-w/2+2,y+7,w,14,7);c.fill();c.globalAlpha=al;rr(c,x-w/2,y,w,15,7.5);c.fillStyle=b;c.fill();c.save();c.clip();c.fillStyle=a;c.fillRect(x-w/2,y,w,7.5);c.fillStyle='rgba(255,255,255,.5)';c.fillRect(x-w/2,y,w,3);if(fn)fn();c.restore();rr(c,x-w/2,y,w,15,7.5);c.lineWidth=2.6;c.strokeStyle='#000';if(ty==='b')c.setLineDash([7,5]);c.stroke();c.setLineDash([])};
    if(ty==='c'){bw('#f3d3a2','#c98f55');c.lineWidth=2.2;c.beginPath();c.moveTo(x-8,y);c.lineTo(x-1,y+6);c.lineTo(x-5,y+15);c.moveTo(x+14,y);c.lineTo(x+10,y+7);c.moveTo(x-22,y+15);c.lineTo(x-19,y+9);c.stroke()}
    else if(ty==='f'){const pf=1-q.dip*.5;c.beginPath();c.moveTo(x+w/2-5,y+7);c.lineTo(x+w/2+9,y+1);c.lineTo(x+w/2+9,y+13);c.closePath();c.fillStyle='#ff9a5c';c.fill();c.stroke();c.beginPath();c.ellipse(x,y+7,w/2,10*pf,0,0,TAU);c.fillStyle='#ffc06b';c.fill();c.stroke();c.fillStyle='rgba(255,255,255,.5)';c.beginPath();c.ellipse(x-4,y+2,w*.3,2.5,0,0,TAU);c.fill();c.fillStyle='#fff';c.lineWidth=2;c.beginPath();c.arc(x-8,y+6,3.4,0,TAU);c.fill();c.stroke();c.beginPath();c.moveTo(x+6,y+4);c.lineTo(x+12,y+9);c.moveTo(x+12,y+4);c.lineTo(x+6,y+9);c.stroke()}
    else if(ty==='m')bw('#7be9f7','#17a9c9',()=>{c.fillStyle='rgba(0,0,0,.55)';const o=(T*30)%14;for(let j=-w;j<w;j+=14){const xx=x+j+o*Math.sign(Math.cos(T*q.spd+q.ph));c.beginPath();c.moveTo(xx+4,y);c.lineTo(xx+9,y);c.lineTo(xx+5,y+15);c.lineTo(xx,y+15);c.fill()}});
    else if(ty==='b'){bw('#ffffff','#cdbcf5');c.fillStyle='#000';for(const d of[-7,7]){c.beginPath();c.ellipse(x+d,y+7.5,2.3,3.2,0,0,TAU);c.fill()}}
    else if(ty==='p'){const d=q.dir>0?1:-1,o=(T*26)%18;bw('#ffe45c','#ffab1f',()=>{c.strokeStyle='#000';c.lineWidth=3;c.lineJoin='miter';for(let j=-w;j<w;j+=18){const X=x+j+o*d;c.beginPath();c.moveTo(X-d*4,y+2);c.lineTo(X+d*3,y+7.5);c.lineTo(X-d*4,y+13);c.stroke()}c.lineJoin='round'})}
    else if(ty==='r')bw('#ffffff','#ffd3e4',()=>{c.fillStyle='#ff5fa2';for(let j=0;j<6;j+=2)c.fillRect(x-w/2+j*w/6,y,w/6,16);c.fillStyle='rgba(255,255,255,.5)';c.fillRect(x-w/2,y,w,3)});
    else{if(ty==='l'){c.strokeStyle=FG;c.globalAlpha=al*.3;c.lineWidth=2;c.setLineDash([3,6]);c.beginPath();c.moveTo(x,sy(q.y0+q.amp)-4);c.lineTo(x,sy(q.y0-q.amp)+18);c.stroke();c.setLineDash([]);c.globalAlpha=al}
      bw(css(HC2[5]),css(HC2[6]));
      if(ty==='l'){c.fillStyle='#fff';c.strokeStyle='#000';c.lineWidth=2.4;for(const[d,v]of[[-11,1],[11,-1]]){c.beginPath();c.moveTo(x+d-7,y+7.5+4.5*v);c.lineTo(x+d,y+7.5-5.5*v);c.lineTo(x+d+7,y+7.5+4.5*v);c.closePath();c.stroke();c.fill()}}
      if(ty==='s'){const h=14-q.dip*8;for(const[lw,cl]of[[5.5,'#000'],[2.5,'#e8eef5']]){c.lineWidth=lw;c.strokeStyle=cl;c.beginPath();for(let i=0;i<=6;i++)c.lineTo(x-9+(i%2)*18,y-i*h/6);c.stroke()}c.strokeStyle='#000';c.lineWidth=2.6;rr(c,x-15,y-h-7,30,8,4);c.fillStyle='#ff2d55';c.fill();c.stroke();c.fillStyle='rgba(255,255,255,.55)';c.fillRect(x-10,y-h-5,18,2)}}}
  c.globalAlpha=1}
