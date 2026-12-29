// ───────────────────────── Rundherum: gleiche Uhr, Pause-Fenster, Bildschirm an, Neuverbinden, Hilfe ─────────────────────────
// Alle Handys richten ihre Uhr nach dem Admin, damit Countdown, Plattformen und Lava überall gleich laufen
const clk={ref:null,best:-1e12,n:0,t:0,done:0};
function clkIn(id,tm){if(!tm||Net.opener)return;let ref=null,min=Net.id;for(const[k,o]of others){if(o.ad){ref=k;break}if(k<min)min=k}ref=ref||min;if(id!==ref)return;
  if(clk.ref!==ref)Object.assign(clk,{ref,best:-1e12,n:0,t:performance.now(),done:0});const d=tm-dnow();if(d>clk.best)clk.best=d;clk.n++;
  if(clk.n<8||performance.now()-clk.t<(clk.done?9000:800))return;const x=clk.best+35;if(Math.abs(x)>(clk.done?200:70)){clkOff+=x;if(roundT0&&!waitGo)setT0(roundT0)}Object.assign(clk,{done:1,best:-1e12,n:0,t:performance.now()})}
// Spielwechsel: nichts aus dem alten Spiel mitnehmen
function gameSwitch(){Object.assign(me,{item:null,queue:[],e:{},stuck:null,jet:0,cd:{},rsT:0,out:false,deaths:0,rage:0,mxl:null});for(const a of[missiles,kicks,hams,birds,fists,timers,alerts,holes,shots,feed,parts,bubbles,decoys])a.length=0;bananas.clear();picked.clear();inkT=spatT=rainT=0;shake=flash=0;itemBtn()}
const crew=()=>Net.kind==='host'?Net.conns.size:0;
let goT='';function goLabel(){if(BOT)return;const h=!playing&&Net.kind==='host',n=h?crew():0,t=h?(mode===selMode?'WEITER':n?'ALLE MITNEHMEN':'WECHSELN'):'SPIELEN';if(t!==goT){goT=t;$('#go').textContent=t;$('#go').classList.toggle('sm',t.length>8);$('#fr').innerHTML=h?'RAUM<br>SCHLIESSEN':'MIT<br>FREUNDEN'}const g=$('#goh');if(g.hidden!==!(n&&mode!==selMode))g.hidden=!(n&&mode!==selMode)}
setInterval(goLabel,400);
// Pause-Fenster
let pauT=0;const paused=()=>!!pauT;
const pauseOn=o=>{const p=$('#pause'),solo=Net.kind==='solo';if(o){letGo();const n=crew();$('#pOut').textContent=n?'ANDERES SPIEL WÄHLEN':'SPIEL VERLASSEN';$('#pHint').textContent=solo?'Pause':'Das Spiel läuft weiter!'+(n?' Beim Wechsel '+(n>1?'kommen alle '+n+' Mitspieler':'kommt dein Mitspieler')+' mit.':'')}
  // allein: echte Pause, auch die Uhr der Runde bleibt stehen
  if(solo&&o&&!pauT)pauT=performance.now();else if(!o&&pauT){const d=performance.now()-pauT;pauT=0;clkOff-=d;for(const b of Bots.list)if(b.api)b.api.shift(d);for(const q of others.values())q.lastT=performance.now()}
  p.classList.toggle('open',o)};
function leaveGame(){pauseOn(false);$('#how').classList.remove('open');$('#inv').classList.remove('open');playing=false;if(Net.kind==='host'&&crew())sendState();else Net.close();svSig='';$('#start').classList.remove('hide');$('#bar').style.display='none';$('#menuBtn').style.display='none';$('#taunts').style.display='none';wake(false);goLabel();lobbyUI()}
// Knöpfe im Spiel reagieren direkt auf den Finger, auch wenn ein anderer gerade lenkt. Der Klick, den das Handy
// danach noch nachschickt, wird verschluckt – sonst schließt er das Menü gleich wieder oder trifft etwas dahinter.
let eatT=0;addEventListener('click',e=>{if(e.isTrusted&&performance.now()<eatT){e.stopPropagation();e.preventDefault()}},true);
const tapOn=(el,fn,down)=>{let id=null;el.addEventListener('pointerdown',e=>{if(e.button>0)return;if(down){e.preventDefault();eatT=performance.now()+450;fn(e)}else if(!el.fromSelf||e.target===el)id=e.pointerId});
  if(!down)el.addEventListener('pointerup',e=>{if(e.pointerId!==id)return;id=null;const r=el.getBoundingClientRect();if(e.clientX<r.left-8||e.clientX>r.right+8||e.clientY<r.top-8||e.clientY>r.bottom+8)return;eatT=performance.now()+450;fn(e)});
  el.addEventListener('pointercancel',()=>id=null);el.addEventListener('click',e=>{if(e.detail===0)fn(e)})};
$('#pause').fromSelf=1;tapOn($('#menuBtn'),()=>pauseOn(true),1);tapOn($('#pGo'),()=>{audioOn();pauseOn(false)});tapOn($('#pOut'),leaveGame);tapOn($('#pause'),()=>pauseOn(false));
// Zurück-Taste und Wischgeste am Rand: Pause-Fenster statt Spiel verlassen
const histIn=()=>{if(BOT||LANB)return;try{if(!(history.state&&history.state.g))history.pushState({g:1},'')}catch(e){}};
addEventListener('popstate',()=>{if(!playing)return;histIn();pauseOn(!$('#pause').classList.contains('open'))});
// Musik, Geräusche und Vibration
function setOpt(k,v){if(k==='blut'){BLOOD=v==='1'?'#d4001a':'#35b34a';store.set('hbl',v);document.body.classList.toggle('slime',v!=='1');for(const b of document.querySelectorAll('[data-o="blut"]'))b.classList.toggle('on',b.dataset.v===v);return}if(k==='mus'){mus=v;store.set('hmus',v)}else if(k==='snd'){snd=v==='1';store.set('hsnd',v)}else{vib=v==='1';store.set('hvib',v)}for(const b of document.querySelectorAll('[data-o="'+k+'"]'))b.classList.toggle('on',b.dataset.v===v)}
for(const b of document.querySelectorAll('[data-o]'))b.addEventListener('click',()=>{const k=b.dataset.o;setOpt(k,b.dataset.v);audioOn();if(k==='snd')SFX.item();else if(k==='vib')buzz(40);else SFX.tick()});setOpt('snd',snd?'1':'0');setOpt('vib',vib?'1':'0');setOpt('mus',mus);setOpt('blut',store.get('hbl','1'));
// iPhone schaltet den Ton nach Anrufen oder Sperren ab – beim nächsten Tippen wieder an
addEventListener('pointerdown',()=>{if(AC&&AC.state!=='running')try{AC.resume()}catch(e){}},{capture:true,passive:true});
// Bildschirm bleibt an, solange gespielt wird
let wl=null;async function wake(on){if(BOT)return;try{if(on){if(!wl&&navigator.wakeLock&&!document.hidden){wl=await navigator.wakeLock.request('screen');wl.addEventListener('release',()=>{wl=null})}}else if(wl){const w=wl;wl=null;await w.release()}}catch(e){wl=null}}
document.addEventListener('visibilitychange',()=>{if(BOT)return;if(document.hidden){if(playing&&Net.kind==='solo')pauseOn(true)}else if(playing)wake(true)});
// So geht's: kurze Hilfe im Warteraum
const LR=()=>ctl==='tilt'?'Handy neigen = lenken':'Links / rechts halten = lenken';
function helpFor(){if(isMix(mode))return['RENN!-Teil: tippen = springen','HÜPF!-Teil: '+(ctl==='tilt'?'neigen':'links / rechts halten')+' = lenken',mode===72?'Ohne Ziel: Wie weit kommst du?':'Wer zuerst im Ziel ist, gewinnt'];
  if(isRunMode(mode))return['Tippen = springen, noch mal = Doppelsprung','Die Walze kommt von hinten: nicht trödeln!','Wer zuerst im Ziel ist, gewinnt'];
  return[LR(),'Kisten holen und andere ärgern',mode===1?'Bleib über der Lava, der Letzte gewinnt':mode===2?'Wer 4 Minuten Erster war, gewinnt':isRace()?'Wer zuerst '+mode+' m hoch ist, gewinnt':'Ohne Ziel: Wie hoch kommst du?']}
let hlp=0;function drawHelp(){hlp=0;const top=H*.57+78/SC+10,bot=H-(RUN?150:118),n=Math.min(3,Math.floor((bot-top-18)/25));if(n<2)return;hlp=1;const h=18+n*25,y=top+Math.min(26,(bot-top-h)/2),L=helpFor();if(n<3)L.splice(1,1);ctx.save();ctx.textAlign='left';rr(ctx,30,y,W-60,h,20);ctx.globalAlpha=.92;ctx.fillStyle='#fff';ctx.fill();ctx.globalAlpha=1;ctx.lineWidth=3.5;ctx.strokeStyle='#000';ctx.stroke();
  L.forEach((t,i)=>{const yy=y+27+i*25;ctx.fillStyle=['#7be9f7','#ffb3c1','#ffd400'][i];ctx.beginPath();ctx.arc(53,yy-5,9,0,TAU);ctx.fill();ctx.lineWidth=2.5;ctx.stroke();ctx.fillStyle='#000';ctx.font='800 15px system-ui';const w=ctx.measureText(t).width;if(w>W-118)ctx.font='800 '+(15*(W-118)/w)+'px system-ui';ctx.fillText(t,70,yy)});ctx.restore()}
// Ergebnis: bis zu sechs Plätze, der eigene immer dabei
function winRows(l){const n=l.length,mi=l.findIndex(e=>e.me),r=l.slice(0,6).map((e,i)=>[i,e]);if(mi>=6)r[5]=[mi,l[mi]];return r}
const cdX=()=>Math.max(58,56/SC);

// ───────── Winterzeit: Schnee und Lichterkette im Menü, von selbst nur vom 1. Dezember bis 6. Jänner
const XM=!BOT&&(d=>d.getMonth()===11||d.getMonth()===0&&d.getDate()<=6)(new Date()),xmC=$('#xm'),xmX=xmC.getContext('2d');let xmN=0,xmY=110;
if(XM){xmC.hidden=false;document.body.classList.add('xm')}
function xmTick(dt){if(!XM||document.hidden)return;const q=Math.min(2,window.devicePixelRatio||1),w=innerWidth,h=innerHeight,c=xmX;if(xmC.width!==Math.round(w*q)||xmC.height!==Math.round(h*q)){xmC.width=Math.round(w*q);xmC.height=Math.round(h*q);xmN=0}if(xmN++%20===0)xmY=$('#games').getBoundingClientRect().bottom+3;
  c.setTransform(q,0,0,q,0,0);c.clearRect(0,0,w,h);
  for(let i=0;i<64;i++){const r=1.3+hash(i)*3,sp=16+r*13,x=((hash(i*3)*(w+60)+Math.sin(now*(.5+hash(i*5)*.6)+i)*16+now*5)%(w+40))-20,y=(hash(i*7)*(h+30)+now*sp)%(h+30)-15;c.globalAlpha=.55+.45*hash(i*11);c.beginPath();c.arc(x,y,r+.9,0,TAU);c.fillStyle='rgba(110,165,205,.55)';c.fill();c.beginPath();c.arc(x,y,r,0,TAU);c.fillStyle='#fff';c.fill()}c.globalAlpha=1;
  if(h<=760&&document.body.classList.contains('hs'))return;const n=Math.max(3,Math.round(w/130)),sw=w/n,f=u=>{const k=u%1;return xmY+4*k*(1-k)*17};c.lineWidth=2.6;c.strokeStyle='#1d3b2c';c.beginPath();for(let u=0;u<=n;u+=.05)c.lineTo(u*sw,f(Math.min(u,n-1e-6)));c.stroke();
  for(let i=0;i<n*4;i++){const u=(i+.5)/4,x=u*sw,y=f(u)+7,on=Math.floor(now*1.6+i)%4!==0,col=['#ff3b4d','#ffd400','#2fd16b','#3fb4ff'][i%4];if(on){const g=c.createRadialGradient(x,y,1,x,y,15);g.addColorStop(0,col);g.addColorStop(1,'rgba(255,255,255,0)');c.globalAlpha=.55;c.fillStyle=g;c.beginPath();c.arc(x,y,15,0,TAU);c.fill();c.globalAlpha=1}c.fillStyle='#1d3b2c';c.fillRect(x-2.2,y-8,4.4,5);c.beginPath();c.ellipse(x,y,4.3,5.8,0,0,TAU);c.fillStyle=on?col:'#8d99a6';c.fill();c.lineWidth=2;c.strokeStyle='#000';c.stroke();if(on){c.fillStyle='rgba(255,255,255,.85)';c.beginPath();c.arc(x-1.4,y-2,1.3,0,TAU);c.fill()}}}
