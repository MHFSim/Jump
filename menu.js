// ───────────────────────── Menü: spielen, Gegner, Freunde ─────────────────────────
const codeEl=$('#code'),startBtn=$('#startBtn');startBtn.addEventListener('click',e=>{e.stopPropagation();audioOn();adminStart()});['touchstart','pointerdown'].forEach(ev=>startBtn.addEventListener(ev,e=>e.stopPropagation()));
const SN=['Leicht','Mittel','Schwer'];
function botUI(){$('#bN').textContent=botN;$('#bT').textContent=botN===1?'Computergegner':botN?'Computergegner':'allein spielen';$('#bS b').textContent=SN[botS];$('#bS').dataset.s=botS;$('#bM').disabled=botN<=0;$('#bP').disabled=botN>=5;for(const b of document.querySelectorAll('[data-f]'))b.classList.toggle('on',(b.dataset.f==='1')===botF)}
const setBots=(n,s)=>{botN=clamp(n,0,5);botS=(s+3)%3;store.set('hbn',botN);store.set('hbs',botS);audioOn();SFX.tick();botUI()};
$('#bM').addEventListener('click',()=>setBots(botN-1,botS));$('#bP').addEventListener('click',()=>setBots(botN+1,botS));$('#bS').addEventListener('click',()=>setBots(botN,botS+1));
for(const b of document.querySelectorAll('[data-f]'))b.addEventListener('click',()=>{botF=b.dataset.f==='1';store.set('hbfr',botF?1:0);if(botF&&!botN)botN=3;SFX.tick();botUI()});botUI();
const friends=o=>{$('#fsheet').classList.toggle('open',o);$('#dim').classList.toggle('open',o)};
// Spiel starten: allein sofort, als Gastgeber mit allen, die schon da sind
function begin(){const same=Net.code&&mode===selMode&&round&&Net.kind==='host';if(!same){mode=selMode;round=1;roundOver=false;winInfo=null}startGame();Bots.fill();sendBeacon()}
let soT=0;function soloGo(){clearInterval(soT);const t0=performance.now();soT=setInterval(()=>{if(!playing||Net.kind!=='solo'||!waitGo){clearInterval(soT);return}if(paused())return;if(Bots.ready()&&others.size>=Bots.list.length||performance.now()-t0>6000){clearInterval(soT);adminStart()}},120)}
$('#go').addEventListener('click',()=>{if(playing||Net.want)return;if(Net.kind!=='host')Net.solo();begin();if(Net.kind==='solo'){if(store.get('hh'+game,'')!=='1')how(true);else soloGo()}});
$('#fr').addEventListener('click',()=>{audioOn();SFX.swish();if(Net.kind==='host'){Net.close();goLabel();toast('Raum geschlossen');return}friends(true)});
$('#fshut').addEventListener('click',()=>{SFX.tick();friends(false)});
if(!LANB&&!BOT){$('#hostGo').hidden=true;$('#frB').hidden=true;$('#frC').hidden=true}
$('#hostGo').addEventListener('click',()=>{const e=Net.host();if(e){toast(e==='wlan'?'Kein WLAN gefunden. Verbinde dich mit einem WLAN oder schalte den Hotspot ein.':'Das Spiel konnte nicht geöffnet werden.');return}friends(false);begin();invite(true)});
codeEl.addEventListener('input',()=>{codeEl.value=codeEl.value.replace(/\D/g,'').slice(0,4)});codeEl.addEventListener('keydown',e=>{if(e.key==='Enter')$('#join').click()});
$('#join').addEventListener('click',()=>{const c=codeEl.value,my=LANB?LANB.ip():'',oct=+c.slice(0,3);if(!/^\d{4}$/.test(c)||oct<1||oct>254){codeEl.classList.remove('bad');void codeEl.offsetWidth;codeEl.classList.add('bad');codeEl.focus();return}
  if(!my){toast('Kein WLAN gefunden. Verbinde dich mit demselben WLAN wie der Gastgeber.');return}codeEl.blur();toast('Verbinde …');Net.join(my.split('.').slice(0,3).join('.')+'.'+oct,47800+(+c[3]))});
// Einladen: QR-Code für iPhones und alle ohne App
function invite(o){if(o){const a='http://'+Net.ip+':'+Net.port;$('#ivC').textContent=Net.code;$('#ivA').textContent=a.slice(7);qrDraw($('#ivQ'),a)}$('#inv').classList.toggle('open',o)}
$('#invBtn').addEventListener('click',()=>{SFX.tick();invite(true)});$('#ivX').addEventListener('click',()=>{SFX.tick();invite(false)});
// So geht's: beim ersten Mal in jedem Spiel
function how(o){if(o){$('#hwT').textContent=['HÜPF!','RENN!','CHAOS PUR'][gOf(mode)];const L=$('#hwL');L.textContent='';const ic=[RUN||MIX?'tap':'lr','box','goal'],tx=helpFor();tx.forEach((t,i)=>{const d=document.createElement('div'),c=document.createElement('canvas'),s=document.createElement('span');c.width=c.height=112;hwIcon(c.getContext('2d'),ic[i]);s.textContent=t;d.append(c,s);L.append(d)})}$('#how').classList.toggle('open',o)}
function hwIcon(c,k){c.scale(2,2);c.lineWidth=3.5;c.lineCap=c.lineJoin='round';c.strokeStyle='#000';if(k==='lr'){for(const d of[-1,1]){c.fillStyle=d<0?'#7be9f7':'#ffb3c1';c.beginPath();c.moveTo(28+d*24,28);c.lineTo(28+d*7,14);c.lineTo(28+d*7,42);c.closePath();c.fill();c.stroke()}}
  else if(k==='tap'){c.fillStyle='#ffe27a';c.beginPath();c.arc(28,34,13,0,7);c.fill();c.stroke();for(const a of[-2.3,-1.57,-.85]){c.beginPath();c.moveTo(28+Math.cos(a)*19,34+Math.sin(a)*19);c.lineTo(28+Math.cos(a)*27,34+Math.sin(a)*27);c.stroke()}}
  else if(k==='box'){c.save();c.translate(28,28);c.rotate(-.12);rr(c,-17,-17,34,34,8);c.fillStyle='#38d6e8';c.fill();c.stroke();c.fillStyle='#fff';c.font='900 24px system-ui';c.textAlign='center';c.textBaseline='middle';c.lineWidth=5;c.strokeText('?',0,1);c.fillText('?',0,1);c.restore()}
  else{c.beginPath();c.moveTo(16,50);c.lineTo(16,8);c.stroke();c.fillStyle='#39ff14';c.beginPath();c.moveTo(17,9);c.lineTo(46,18);c.lineTo(17,28);c.closePath();c.fill();c.stroke()}}
$('#hwGo').addEventListener('click',()=>{store.set('hh'+gOf(mode),1);how(false);SFX.jump();if(Net.kind==='solo')soloGo()});
$('#howAgain').addEventListener('click',()=>{for(const g of[0,1,2])store.set('hh'+g,'');SFX.tick();toast('Die Erklärung kommt beim nächsten Start.')});
$('#verN').textContent='Boinkies JUMP '+VER;
// Zurück-Taste (Android): true = schon erledigt, false = App schließen
$('#privB').addEventListener('click',()=>{SFX.tick();$('#priv').classList.add('open')});$('#pvX').addEventListener('click',()=>{SFX.tick();$('#priv').classList.remove('open')});
for(const b of document.querySelectorAll('[data-l]')){b.classList.toggle('on',b.dataset.l===LANG);b.addEventListener('click',()=>{if(b.dataset.l===LANG)return;store.set('lang',b.dataset.l);try{history.replaceState(null,'','#'+b.dataset.l)}catch(e){}setTimeout(()=>location.reload(),150)})}
window.lanBack=()=>{for(const id of['#priv','#inv','#fsheet','#sheet'])if($(id).classList.contains('open')){if(id==='#priv')$(id).classList.remove('open');else if(id==='#inv')invite(false);else if(id==='#fsheet')friends(false);else sheet(false);return true}
  if(playing){if($('#how').classList.contains('open')){leaveGame();return true}pauseOn(!$('#pause').classList.contains('open'));return true}return false};
if(BOT)$('#splash').remove();else{const c=$('#spF').getContext('2d'),K=[17,16,22,14],go=t=>{if(!$('#spF'))return;c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,840,300);const f=FG,b=BG;FG='#000';BG='#fff';K.forEach((s,i)=>{const h=Math.abs(Math.sin(t/330+i*.8)),x=150+i*180;c.setTransform(1,0,0,1,0,0);c.fillStyle='#000';rr(c,x-66,262,132,30,15);c.fill();c.fillStyle='#4fc46a';rr(c,x-60,264,120,20,10);c.fill();c.translate(x,256-h*70);c.scale(2.7,2.7);drawDude(c,{skin:s,col:(i*3+1)%12,ci:(i*3+1)%12,face:i%2?-1:1,sq:h<.12?.3:0,vx:0,vy:h>.3?300:0,e:{},punchT:-9},t/1000+i,false)});FG=f;BG=b;requestAnimationFrame(go)};requestAnimationFrame(go)}
if(!BOT)setTimeout(()=>{$('#splash').classList.add('weg');setTimeout(()=>$('#splash').remove(),500)},1700);
