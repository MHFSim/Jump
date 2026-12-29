// ───────────────────────── CHAOS PUR: RENN! und HÜPF! in einem Rennen ─────────────────────────
// Laufstrecken und Kletterstrecken wechseln sich ab. Jede Strecke nutzt ihre eigenen Koordinaten;
// wer gerade woanders ist, bekommt eine gedachte Position davor oder dahinter – so treffen alle Items weiter.
const MXR=5400,MXU=4500,MXN=9,MXRT=[[0,[0,0,0,0,0,1]],[1400,[3,3,3,3,3,4]],[1400,[4,5,5,5,6]],[-700,[6,6,6,7]],[0,[8]]],MXHW=[0,9,6,8,5,7,2,4,3,1],MXHV=[0,5,3,4,2,1],mxC=[];
const mxS=i=>{if(mxC[i])return mxC[i];const p=i?mxS(i-1):null,run=i%2===0,j=i>>1,r=MXRT[j%5];return mxC[i]={i,run,len:run?MXR:MXU,p0:p?p.p0+p.len:0,d:Math.min(run?1:.7,i*(run?.1:.075)),h0:r[0],z:r[1],hw:MXHW[j%10],hv:MXHV[j%6]}};
const MXL=mxS(MXN-1).p0+mxS(MXN-1).len,mxLast=()=>mode===71&&me.sg===MXN-1,mxB=new Map();let mxH=[],mxPan=null,mxCv=null,mxCv2=null,mxPreT=-9,mxT0=-9,mxMark=0,mxDie=0,mxRec=+store.get('hbm',0)||0,mnRun=true,mnT=0;
const mxP=()=>mxCur?mxCur.p0+clamp(RUN?me.x:me.y,0,mxCur.len):0,mxOP=o=>{const s=mxS(o.sg|0);return s.p0+clamp(s.run?o.px:o.py,0,s.len)};
function runOn(){const was=MIX;MIX=playing&&isMix(mode);if(MIX){mxCur=mxS(me.sg|0);return mxCur.run}
  if(was){mxSd=0;mxCur=null;me.sg=0;me.mxl=null;me.best=0;rowCache.clear();picked.clear();broken.clear();bananas.clear();holes.length=0;RL.ch.clear();RL.pfL=-1;HC2=PC=null;hK=0;rZone=-1;mxPan=null}return isRunMode(mode)}
function mxFar(o){if(o.sg===me.sg)return;const v=o.mp-mxCur.p0;o.vx=o.vy=0;if(RUN){o.x=v;o.y=rH(clamp(v,0,RL.len))}else{o.x=W/2;o.y=v}}
function mxState(m,o){o.sg=clamp(num(m.sg)|0,0,9999);o.px=num(m.x);o.py=num(m.y);o.mp=mxOP(o);if(o.sg===me.sg){o.x=wrap(o.px);o.y=o.py}else mxFar(o);const k=me.sg+'_'+o.sg;if(o.fr!==k){o.fr=k;o.rx=o.x;o.ry=o.y}}
function mxPre(){try{mxCv=mxCv||document.createElement('canvas');if(mxCv.width!==cv.width||mxCv.height!==cv.height){mxCv.width=cv.width;mxCv.height=cv.height}const c=mxCv.getContext('2d');c.setTransform(1,0,0,1,0,0);c.drawImage(cv,0,0);mxPreT=now;return true}catch(e){return false}}
function mxSnap(d){mxPan=now-mxPreT<.1||mxPre()?{t:0,d}:null;mxPreT=-9}
function mxEnter(i,how){const p=me;if(how)mxSnap(how);p.sg=i;p.mxl=null;bruWeg();const S=mxCur=mxS(i);RUN=S.run;mxSd=(i*50021+round*7919+(Net.sd)*13)|0;
  rowCache.clear();picked.clear();broken.clear();cannonFire.clear();mobT.clear();bananas.clear();for(const[k,b]of mxB.get(i)||[])if(b.end>now)bananas.set(k,b);
  decoys.length=shots.length=parts.length=stains.length=gibs.length=rBalls.length=rFass.length=0;rsq.clear();p.stuck=null;for(const k of['glue','kick','ghost','frozen','quake','stun'])p.e[k]=0;Object.assign(p,{kb:0,dash:0,rsT:0,vx:0,sq:0,jbuf:0,peak:0,fin:0,pz:0,hk:0,punchT:-9,fcT:0,face:1});
  if(S.run){RL.len=S.len;RL.seed=rSeed();RL.ch.clear();RL.pfL=-1;rProf();rZone=-1;rWall=-900;p.x=40;p.y=rH(40)+(how?330:0);p.vy=how?-60:0;p.jumps=how?1:0;p.safeX=80;p.spT=now+1.5;p.face=1;PC=null;camX=Math.max(0,p.x-RW*.24);rcy=rH(40);night=S.h0<-1?1:0;rDark=0}
  else{p.x=W/2;p.y=0;p.vy=1480;HC2=null;hK=S.hv;hKT=now;hLast=now;camY=-90;night=S.hv%2;rowOf(1);burst(p.x,10,18,420);cloud(p.x,6,12)}okX=p.x;okY=p.y;
  holes.length=0;mxH=mxH.filter(h=>h.end>now);for(const h of mxH)if(h.hs===i)mxPut(h);
  for(let k=missiles.length-1;k>=0;k--){const m=missiles[k];if(m.to!==Net.id){missiles.splice(k,1);continue}m.x=RUN?p.x-560:p.x;m.y=RUN?p.y+60:p.y-560;m.vx=RUN?700:0;m.vy=RUN?0:700;m.t=Math.min(m.t,6)}
  for(const o of others.values())if(o.sg!=null){if(o.sg===i){o.x=o.px;o.y=o.py}else mxFar(o);o.rx=o.x;o.ry=o.y;o.fr=i+'_'+o.sg}
  mxT0=now;if(how&&how!=='cut')sendState()}
function mxReset(){bruNeu();me.sg=0;mxB.clear();mxH=[];mxPan=null;for(const o of others.values())if(o.sg!=null){o.sg=0;o.px=80;o.py=0;o.mp=80}mxEnter(0);Object.assign(me,{x:70+Math.random()*90,y:0,vy:0,jumps:0,combo:0,deaths:0,rage:0,mxF:0});rFB=0;camX=0;rcy=0;mxMark=0;mxDie=0;me.mxLate=1}
// Ende einer Strecke: Trampolin nach oben oder Sprung auf die Kante
function mxCheck(){const p=me;if(roundOver||p.mxl)return;if(RUN){if(p.rsT>0||p.x<RL.len||mxLast()||boLive())return;p.mxl={k:'up',t:0};p.x=RL.len;p.vy=1450;p.vx=0;p.jumps=2;p.sq=.6;SFX.spring();SFX.launch();buzz(60);shake=Math.max(shake,8);burst(p.x,p.y+6,18,420);cloud(p.x,p.y+4,10);ftext(p.x,p.y+70,'BOOOING!',30)}
  else if(p.y>=mxCur.len+4){p.mxl={k:'right',t:0};p.y=Math.min(p.y,mxCur.len+120);p.vy=430;p.face=1;p.sq=-.3;SFX.jump();SFX.launch();buzz(40);ftext(W/2,p.y+90,'OBEN!',32)}}
function mxLeap(dt){const p=me,l=p.mxl;l.t+=dt;if(l.k==='up'){p.vy-=500*dt;p.y+=p.vy*dt;p.x+=40*dt;if(Math.random()<.3)P({k:'ring',x:p.x+(Math.random()-.5)*16,y:p.y-6,vy:-240,life:.4,size:5+Math.random()*6});if(l.t>.46)mxEnter(p.sg+1,'up')}
  else{p.vx=900;p.x+=p.vx*dt;p.vy-=G*.7*dt;p.y+=p.vy*dt;if(p.x>W+46)mxEnter(p.sg+1,'right')}}
function mxTick(dt){if(waitGo||now<roundStart)return;const p=me,pr=mxP();
  if(p.mxLate&&now>roundStart+.6){if(p.mxLate===1)p.mxLate=now;else if(now-p.mxLate>1.1){p.mxLate=0;if(dnow()-roundT0>12000&&p.sg===0){const l=[...others.values()].filter(o=>o.in&&o.sg!=null).map(o=>o.sg),s=l.length?Math.min(...l):0;if(s>0){mxEnter(s,'cut');mxMark=mxS(s).p0;addFeed('Du steigst beim Letzten ein')}}}}
  if((p.deaths|0)!==mxDie||p.mxF){mxDie=p.deaths|0;p.mxF=0;mxMark=pr}if(pr<mxMark)mxMark=pr;if(mode===72&&pr-mxMark>mxRec){mxRec=pr-mxMark;mxTick.s=1}if(mxTick.s&&(mxTick.t||0)<now){mxTick.t=now+2;mxTick.s=0;store.set('hbm',Math.round(mxRec))}
  for(const o of others.values())if(o.sg!=null&&o.sg!==p.sg)mxFar(o)}
// ── Items über Streckengrenzen hinweg
const mxLead=()=>{const pr=mxP();let t=null;for(const o of others.values())if(o.in&&o.mp>pr+60&&(!t||o.mp>t.mp))t=o;return t};
function mxPut(h){if(h.y==null)h.y=RUN?rH(h.x)+120:1000;holes.push(h)}
function mxUse(k){const p=me;if(k==='rakete'&&!RUN){p.e.rocket=1.15;p.e.ghost=0;return true}
  if(k==='tausch'){const t=mxLead();if(!t||t.sg===p.sg)return false;Net.send({t:'item',k,to:t.id,x:p.x|0,y:p.y|0});const g=mxP();mxTo(t.sg,t.px,t.py);mxMark+=Math.max(0,mxP()-g);addFeed((p.name||'Du')+' tauscht mit '+t.name);return true}
  if(k==='loch'){const t=mxLead();let s=t?t.sg:p.sg,q=t?(mxS(s).run?t.px:t.py):RUN?p.x:p.y;q+=mxS(s).run?1500:1000;if(q>mxS(s).len-500){if(mode===71&&s>=MXN-1)q=mxS(s).len-500;else{s++;q=mxS(s).run?1300:900}}
    const S=mxS(s),h={id:Net.id.slice(-5)+(Math.random()*1e5|0),x:S.run?q:60+Math.random()*(W-120),y:S.run?null:q,at:now+5,end:now+30,own:Net.id,hs:s};mxH.push(h);if(s===p.sg)mxPut(h);Net.send({t:'item',k,x:h.x|0,y:S.run?null:h.y|0,h:h.id,hs:s});alerts.push({txt:'DEIN SCHWARZES LOCH',end:now+5});addFeed((p.name||'Du')+' öffnet ein SCHWARZES LOCH!');return true}
  return false}
function mxTo(sg,x,y){const p=me;if(sg!==p.sg)mxEnter(sg,'cut');if(RUN){p.x=p.safeX=clamp(x,60,RL.len-80);p.y=Math.max(rH(p.x),y)+20;p.vy=0;p.jumps=1;camX=Math.max(0,p.x-RW*.24);rcy=rH(p.x)}else{p.x=wrap(x);p.y=clamp(y,0,mxCur.len-60);p.vy=JUMP*.8;p.peak=p.y;camY=Math.max(-90,p.y-H*.42)}p.spT=now+1.2;p.vx=0;p.e.ghost=0;burst(p.x,p.y+18,16,300,'ring');SFX.morph()}
// true = Nachricht ist erledigt
function mxMsg(m,id,o){if(m.t==='bh'){boHit(clamp(num(m.sg)|0,0,9999),clamp(num(m.d),0,5),o.name);return true}const sg=num(m.sg)|0,far=sg!==me.sg,k=str(m.k,12);
  if(m.t==='item'&&k==='loch'){const h={id:str(m.h,16),x:num(m.x),y:m.y==null?null:num(m.y),at:now+5,end:now+30,own:id,hs:num(m.hs)|0};mxH.push(h);if(h.hs===me.sg)mxPut(h);addFeed(o.name+' öffnet ein SCHWARZES LOCH!');if(h.hs===me.sg)alerts.push({txt:'SCHWARZES LOCH',end:now+5});return true}
  if(m.t==='gulp'){const h=mxH.find(h=>h.id===m.h);if(h)h.end=now;return false}
  if(m.t==='item'&&k==='banane'){if(!mxB.has(sg))mxB.set(sg,new Map());mxB.get(sg).set(num(m.pid)|0,{own:id,end:now+40})}
  if(m.t==='ban'){const b=mxB.get(sg);if(b)b.delete(num(m.pid)|0)}
  if(m.t==='item'&&k==='tausch'&&m.to===Net.id){if(me.out)return true;mxTo(sg,num(m.x),num(m.y));mxMark=Math.min(mxMark,mxP());ftext(me.x,me.y+80,'GETAUSCHT!',22);shake=12;flash=.3;buzz(100);addFeed(o.name+' tauscht mit dir');sendState();return true}
  if(!far)return false;
  if(m.t==='punch'){o.punchT=now;return true}if(m.t==='die'){o.dead=true;addFeed(o.name+' '+(DEATHS[str(m.c,8)]||DEATHS.pit)[1]+' ✖'+((o.dth|0)+1));return true}
  if(m.t==='pick'){if(m.g)addFeed(o.name+' öffnet eine GOLDENE KISTE!');return true}if(m.t==='ban'){addFeed(o.name+' rutscht auf der Banane aus!');return true}
  if(m.t==='item'){if(k==='banane'){addFeed(o.name+' legt eine Bananenschale');return true}if(k==='koeder')return true;if(k==='furz'){addFeed(o.name+' furzt');return true}return false}
  return['shot','cn','es','pst','re','mk'].includes(m.t)}
// ── Zeichnen: Kante oben, Trampolin am Ende, Kameraschwenk, Anzeige
function mxTop(){const y=sy(mxCur.len);if(y<-120||y>H+60)return;const n=mxS(mxCur.i+1),z=n.z[0],sky=z===3||z===4,x0=W*.2,c=PALS[z];ctx.save();ctx.lineJoin='round';
  if(sky){ctx.fillStyle='#fff';ctx.strokeStyle='#000';ctx.lineWidth=3;for(let x=x0+16;x<W+40;x+=30){ctx.beginPath();ctx.arc(x,y+34,15+hash(x|0)*7,0,TAU);ctx.fill();ctx.stroke()}rr(ctx,x0,y,W+60-x0,38,14);ctx.fill();ctx.stroke();ctx.strokeStyle='#cfe6ff';ctx.lineWidth=2;for(let x=x0+26;x<W;x+=46){ctx.beginPath();ctx.arc(x,y+16,7,Math.PI,0);ctx.stroke()}}
  else{const f=()=>{ctx.beginPath();ctx.moveTo(x0,y);ctx.lineTo(W+30,y);ctx.lineTo(W+30,y+74);for(let x=W+20,i=0;x>x0+14;x-=26,i++)ctx.lineTo(x,y+(i%2?84:58)+hash(i)*12);ctx.lineTo(x0,y+30);ctx.closePath()};f();ctx.fillStyle=css(c[4]);ctx.fill();ctx.save();ctx.clip();ctx.fillStyle='rgba(0,0,0,.35)';ctx.fillRect(x0,y,W,17);ctx.fillStyle=css(c[5]);ctx.fillRect(x0,y,W,11);ctx.fillStyle='rgba(255,255,255,.45)';ctx.fillRect(x0,y,W,4);ctx.restore();f();ctx.strokeStyle='#000';ctx.lineWidth=3;ctx.stroke()}
  const s=1+Math.sin(now*7)*.05,sx=W*.62;ctx.strokeStyle='#000';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(sx,y);ctx.lineTo(sx,y-46);ctx.stroke();ctx.translate(sx,y-64);ctx.scale(s,s);ctx.beginPath();ctx.moveTo(-62,-19);ctx.lineTo(44,-19);ctx.lineTo(68,0);ctx.lineTo(44,19);ctx.lineTo(-62,19);ctx.closePath();ctx.fillStyle='#ffd400';ctx.fill();ctx.lineWidth=3.5;ctx.stroke();ctx.fillStyle='#000';ctx.font='900 19px system-ui';ctx.textAlign='center';ctx.fillText('RENN!',-4,7);ctx.restore()}
function mxPad(X,Y){const x=X(RL.len),y=Y(rH(RL.len));if(x>RW+130)return;const q=me.mxl?Math.min(1,me.mxl.t*5):0,h=54-26*(1-q)*(me.x>RL.len-14?1:0)+Math.sin(now*4)*2;ctx.save();ctx.lineJoin=ctx.lineCap='round';
  for(const[w,c]of[[11,'#000'],[5.5,'#e8eef5']]){ctx.lineWidth=w;ctx.strokeStyle=c;for(const d of[-34,34]){ctx.beginPath();for(let i=0;i<=6;i++)ctx.lineTo(x+d-12+(i%2)*24,y-i*h/6);ctx.stroke()}}
  rr(ctx,x-68,y-h-13,136,17,8);ctx.fillStyle='#ff2d55';ctx.fill();ctx.lineWidth=3.5;ctx.strokeStyle='#000';ctx.stroke();ctx.fillStyle='rgba(255,255,255,.55)';ctx.fillRect(x-56,y-h-10,112,4);
  for(let i=0;i<3;i++){const u=(now*1.1+i/3)%1,yy=y-h-40-u*150;ctx.globalAlpha=Math.sin(u*Math.PI);ctx.beginPath();ctx.moveTo(x-26,yy);ctx.lineTo(x,yy-24);ctx.lineTo(x+26,yy);ctx.lineWidth=13;ctx.strokeStyle='#000';ctx.stroke();ctx.lineWidth=7;ctx.strokeStyle='#ffd400';ctx.stroke()}ctx.globalAlpha=1;
  const sx=x-150,s=1+Math.sin(now*7)*.05;ctx.lineWidth=5;ctx.strokeStyle='#000';ctx.beginPath();ctx.moveTo(sx,y);ctx.lineTo(sx,y-60);ctx.stroke();ctx.translate(sx,y-84);ctx.scale(s,s);rr(ctx,-52,-22,104,44,9);ctx.fillStyle='#ffd400';ctx.fill();ctx.lineWidth=3.5;ctx.stroke();ctx.fillStyle='#000';ctx.font='900 21px system-ui';ctx.textAlign='center';ctx.fillText('HÜPF! ↑',0,8);ctx.restore()}
function mxPanDraw(dt){const p=mxPan;if(!p)return;p.t+=dt/(p.d==='cut'?.22:.55);if(p.t>=1){mxPan=null;return}const w=cv.width,h=cv.height;ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;
  if(p.d==='cut'){ctx.fillStyle='#fff';ctx.globalAlpha=1-p.t;ctx.fillRect(0,0,w,h);ctx.globalAlpha=1;return}
  mxCv2=mxCv2||document.createElement('canvas');if(mxCv2.width!==w||mxCv2.height!==h){mxCv2.width=w;mxCv2.height=h}const c=mxCv2.getContext('2d');c.setTransform(1,0,0,1,0,0);c.drawImage(cv,0,0);const e=p.t<.5?2*p.t*p.t:1-Math.pow(-2*p.t+2,2)/2,L=Math.max(6,w*.018);ctx.fillStyle='#000';
  if(p.d==='up'){const y=e*h;ctx.drawImage(mxCv,0,y);ctx.drawImage(mxCv2,0,y-h);ctx.fillRect(0,y-L/2,w,L);ctx.strokeStyle='#fff'}else{const x=(1-e)*w;ctx.drawImage(mxCv,x-w,0);ctx.drawImage(mxCv2,x,0);ctx.fillRect(x-L/2,0,L,h);ctx.strokeStyle='#fff'}
  ctx.lineWidth=w*.007;ctx.globalAlpha=.75*Math.sin(p.t*Math.PI);ctx.beginPath();for(let i=0;i<16;i++){const a=hash(i*7+Math.floor(now*30)),b=hash(i*13+Math.floor(now*30));if(p.d==='up'){ctx.moveTo(a*w,b*h);ctx.lineTo(a*w,b*h+h*.16)}else{ctx.moveTo(a*w,b*h);ctx.lineTo(a*w+w*.3,b*h)}}ctx.stroke();ctx.globalAlpha=1}
const mxCol=s=>css(s.run?(s.z[0]===3?[190,225,255]:s.z[0]===4?PALS[5][5]:PALS[s.z[s.z.length-1]][5]):HP[s.hv][6]);
function mxHud(dt){ctx.setTransform(DPR*SC,0,0,DPR*SC,0,0);ctx.globalAlpha=1;ctx.lineJoin='round';const x0=62,x1=W-26,y=safeT+22,end=mode===72,a=end?Math.max(0,me.sg-1):0,n=end?5:MXN,A=mxS(a),B=mxS(a+n-1),p0=A.p0,p1=B.p0+B.len,X=p=>lerp(x0,x1,clamp((p-p0)/(p1-p0),0,1)),pr=mxP();
  ctx.lineCap='round';ctx.strokeStyle='#000';ctx.lineWidth=17;ctx.beginPath();ctx.moveTo(x0,y);ctx.lineTo(x1,y);ctx.stroke();ctx.lineCap='butt';
  for(let i=a;i<a+n;i++){const s=mxS(i),q0=X(s.p0),q1=X(s.p0+s.len),on=i<=me.sg;ctx.globalAlpha=on?1:.5;ctx.fillStyle=mxCol(s);ctx.fillRect(q0+.7,y-5,q1-q0-1.4,10);ctx.globalAlpha=on?1:.75;ctx.strokeStyle='#fff';ctx.lineWidth=2;const m=(q0+q1)/2;ctx.beginPath();if(s.run){ctx.moveTo(m-2.5,y-3.2);ctx.lineTo(m+1.5,y);ctx.lineTo(m-2.5,y+3.2)}else{ctx.moveTo(m-3.5,y+2);ctx.lineTo(m,y-2.2);ctx.lineTo(m+3.5,y+2)}ctx.stroke()}ctx.globalAlpha=1;
  if(!end){for(let i=0;i<3;i++)for(let j=0;j<3;j++){ctx.fillStyle=(i+j)%2?'#000':'#fff';ctx.fillRect(x1+3+i*4.4,y-15+j*4.4,4.4,4.4)}ctx.fillStyle='#000';ctx.fillRect(x1+1,y-16,2.4,22)}
  const ps=[...others.values()].filter(o=>o.in&&o.mp!=null);let pl=1;const dot=(p,g,big)=>{ctx.fillStyle=PAL[((p.ci??p.col|0)%12+12)%12];ctx.strokeStyle='#000';ctx.lineWidth=big?3:2;ctx.beginPath();ctx.arc(X(g),y,big?8.5:5.5,0,TAU);ctx.fill();ctx.stroke()};for(const o of ps){dot(o,o.mp,0);if(o.mp>pr)pl++}dot(me,pr,1);
  const tx=(s,f,yy,c='#fff',l=5)=>{ctx.font='900 '+f+'px system-ui';ctx.textAlign='center';ctx.lineWidth=l;ctx.strokeStyle='#000';ctx.fillStyle=c;ctx.strokeText(s,W/2,yy);ctx.fillText(s,W/2,yy)};
  tx(Math.round(pr/10)+' m'+(ps.length?'  ·  PLATZ '+pl+' / '+(ps.length+1):''),19,y+30,pl===1&&ps.length?'#ffd400':'#fff',6);
  tx(end?'SERIE '+Math.round((pr-mxMark)/10)+' m · REKORD '+Math.round(mxRec/10)+' m'+(Net.kind==='host'?' · CODE '+Net.code:''):'RUNDE '+(round||1)+' · SIEGE '+(me.wins|0)+(Net.kind==='host'?' · CODE '+Net.code:''),10.5,y+44,'#fff',4);
  // Was muss ich jetzt tun?
  const q=now-mxT0;if(!waitGo&&!winInfo&&now>roundStart&&q>.35&&q<3.1&&me.sg>0){const s=Math.min(1,(q-.35)*6),yy=H*.6,b=Math.sin(now*11)*5;ctx.save();ctx.globalAlpha=Math.min(1,(3.1-q)*3);ctx.translate(W/2,yy);ctx.scale(s,s);const t=RUN?'TIPPEN = SPRINGEN':ctl==='tilt'?'NEIGEN = LENKEN':'HALTEN = LENKEN';rr(ctx,-122,-23,244,44,22);ctx.fillStyle='#000';ctx.fill();ctx.lineWidth=3;ctx.strokeStyle='#fff';ctx.stroke();ctx.fillStyle='#fff';ctx.font='900 20px system-ui';ctx.textAlign='center';ctx.fillText(t,0,6);
    if(!RUN)for(const d of[-1,1]){ctx.beginPath();ctx.moveTo(d*(166+b),0);ctx.lineTo(d*(138+b),-20);ctx.lineTo(d*(138+b),20);ctx.closePath();ctx.fillStyle='#ffd400';ctx.fill();ctx.lineWidth=4;ctx.strokeStyle='#000';ctx.stroke()}ctx.restore()}}
function mxVal(p,w){const g=p===me?mxP():p.mp||0;return{s:w?MXL:g,v:Math.round((w?MXL:g)/10)+' m · ✖'+(p===me?me.deaths|0:p.dth|0)}}
