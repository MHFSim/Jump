// ───────────────────────── Ton: Geräusche ─────────────────────────
let AC=null,SB=null,MB=null,NB=null,snd=store.get('hsnd','1')!=='0',vib=store.get('hvib','1')!=='0',mus=store.get('hmus',snd?'a':'0'),vox=[];
function acInit(c){AC=c;const k=c.createDynamicsCompressor();k.threshold.value=-15;k.knee.value=14;k.ratio.value=6;k.attack.value=.003;k.release.value=.16;const o=c.createGain();o.gain.value=.92;k.connect(o);o.connect(c.destination);SB=c.createGain();SB.gain.value=1.75;SB.connect(k);MB=c.createGain();MB.gain.value=0;MB.connect(k);
  NB=c.createBuffer(1,c.sampleRate*2|0,c.sampleRate);const a=NB.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1;musInit()}
function audioOn(){if(BOT)return;try{if(!AC)acInit(new (window.AudioContext||window.webkitAudioContext)());if(AC.state!=='running')AC.resume()}catch(e){}}
const room=d=>{const t=AC.currentTime;vox=vox.filter(e=>e>t);if(vox.length>40)return false;vox.push(t+d);return true};
// tone = Klang mit Tonhöhe, hiss = Rauschen. at Start, v Lautstärke, w Wellenform, lp Filter von/bis, vb Zittern, r Zufall in der Tonhöhe
function tone(f0,f1,d,o={}){if(!AC||!snd||!room(d+(o.at||0)))return;try{const t=AC.currentTime+(o.at||0),s=AC.createOscillator(),g=AC.createGain(),v=o.v||.1,a=o.a||.004,q=o.r===0?1:1+(Math.random()-.5)*(o.r||.05);s.type=o.w||'triangle';s.frequency.setValueAtTime(f0*q,t);if(f1!==f0)s.frequency.exponentialRampToValueAtTime(Math.max(18,f1*q),t+d*(o.fd||1));
  g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+a);if(o.h)g.gain.setValueAtTime(v,t+a+o.h);g.gain.exponentialRampToValueAtTime(.0005,t+Math.max(d,a+(o.h||0)+.02));let n=s;
  if(o.lp){const f=AC.createBiquadFilter();f.type='lowpass';f.Q.value=o.q||1;f.frequency.setValueAtTime(o.lp,t);if(o.lp2)f.frequency.exponentialRampToValueAtTime(o.lp2,t+d);n.connect(f);n=f}
  if(o.vb){const l=AC.createOscillator(),m=AC.createGain();l.frequency.value=o.vr||7;m.gain.value=o.vb*f0;l.connect(m);m.connect(s.frequency);l.start(t);l.stop(t+d+.02)}
  n.connect(g);g.connect(SB);s.start(t);s.stop(t+d+.03)}catch(e){}}
function hiss(f0,f1,d,o={}){if(!AC||!snd||!room(d+(o.at||0)))return;try{const t=AC.currentTime+(o.at||0),s=AC.createBufferSource(),g=AC.createGain(),f=AC.createBiquadFilter(),v=o.v||.1,a=o.a||.003;s.buffer=NB;s.loop=true;f.type=o.ty||'bandpass';f.Q.value=o.q||1;f.frequency.setValueAtTime(f0,t);f.frequency.exponentialRampToValueAtTime(Math.max(30,f1),t+d);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+a);g.gain.exponentialRampToValueAtTime(.0005,t+d);s.connect(f);f.connect(g);g.connect(SB);s.start(t,Math.random()*1.8);s.stop(t+d+.03)}catch(e){}}
function beep(f0,f1,d,type='square',vol=.07,noise=false){if(noise)hiss(f0,f1,d,{v:vol*1.7});else tone(f0,f1,d,{w:type,v:vol,lp:type==='square'||type==='sawtooth'?clamp(Math.max(f0,f1)*7,500,9000):0,r:.02})}
// Töne passend zur Melodie des Spiels, damit Hüpfen und Münzen zur Musik klingen
const pn=(i,oc=0)=>{const g=typeof game==='number'?game:0,root=[523.25,659.26,783.99,880,587.33][g]||523.25,p=g===0||g===2?[0,2,4,7,9]:[0,3,5,7,10],n=((i%5)+5)%5;return root*2**((p[n]+12*(Math.floor(i/5)+oc))/12)};
const SFX={
  jump(){const f=pn(Math.random()*4|0);tone(f*.45,f,.1,{v:.13,fd:.55});tone(f,f,.15,{v:.055,at:.035,r:.01});tone(f*.25,f*.5,.09,{w:'sine',v:.1})},
  spring(){tone(170,980,.4,{w:'triangle',v:.2,vb:.22,vr:19});tone(340,1700,.24,{v:.09,at:.03})},
  punch(){hiss(500,2800,.09,{v:.3});tone(210,58,.14,{w:'sine',v:.36,at:.05});hiss(1900,700,.08,{v:.45,at:.055})},
  hit(){tone(180,40,.28,{w:'sine',v:.5});hiss(2600,500,.18,{v:.5});tone(640,190,.15,{w:'square',v:.1,lp:2600})},
  shoot(){tone(1500,260,.14,{w:'square',v:.11,lp:5200,lp2:1200});hiss(4200,1200,.07,{v:.25})},
  spit(){hiss(700,2700,.11,{v:.5,q:2.5});tone(480,900,.08,{v:.13,at:.04})},
  splat(){hiss(1100,170,.28,{v:.4,ty:'lowpass'});tone(270,66,.2,{w:'sine',v:.26});hiss(2400,600,.1,{v:.14,at:.07});tone(520,220,.08,{w:'sine',v:.08,at:.13})},
  item(){[0,2,3,5].forEach((n,i)=>tone(pn(n),pn(n),.18,{w:i%2?'triangle':'square',v:i%2?.1:.045,lp:5000,at:i*.055,r:0}));hiss(6000,9000,.25,{v:.03,at:.12})},
  use(){hiss(300,5200,.3,{v:.16});tone(170,780,.28,{w:'sawtooth',v:.08,lp:800,lp2:5200});for(const n of[0,2,3])tone(pn(n),pn(n),.25,{v:.05,at:.19,r:0})},
  taunt(){tone(350,250,.1,{w:'sawtooth',v:.12,lp:1500,q:5});tone(390,240,.15,{w:'sawtooth',v:.12,lp:1300,q:5,at:.13})},
  crumble(){for(let i=0;i<4;i++)hiss(900-i*140,200,.06,{v:.6,at:i*.052});tone(170,58,.26,{w:'sine',v:.18})},
  respawn(){[5,3,2,0].forEach((n,i)=>tone(pn(n,-1),pn(n,-1)*.98,.13,{v:.1,at:i*.07,r:0}));tone(260,620,.12,{w:'sine',v:.18,at:.33})},
  morph(){tone(170,1350,.36,{w:'sawtooth',v:.08,vb:.1,vr:26,lp:900,lp2:4200});[2,3,5,7].forEach((n,i)=>tone(pn(n),pn(n),.12,{v:.05,at:.16+i*.05,r:0}))},
  fart(){tone(108,60,.46,{w:'sawtooth',v:.42,vb:.2,vr:17,lp:760,lp2:380,q:6,r:.3});hiss(320,170,.3,{v:.09});tone(140,90,.12,{w:'square',v:.1,lp:500,q:5,at:.42,vb:.3,vr:30})},
  zap(){tone(2500,110,.3,{w:'sawtooth',v:.12,vb:.3,vr:46,lp:6500,lp2:600});hiss(5200,900,.22,{v:.2,ty:'highpass'});hiss(500,55,.9,{v:.42,ty:'lowpass',at:.1});tone(70,34,.7,{w:'sine',v:.3,at:.1})},
  hick(){tone(420,1080,.08,{v:.24});tone(500,260,.05,{v:.12,at:.09})},
  stomp(){tone(320,56,.17,{w:'sine',v:.42});hiss(1300,300,.08,{v:.2});tone(pn(2),pn(4),.12,{w:'square',v:.045,lp:4000,at:.05,r:0})},
  launch(){hiss(300,4200,.75,{v:.6,a:.05});tone(85,720,.62,{w:'sawtooth',v:.11,lp:400,lp2:4200});tone(62,38,.5,{w:'sine',v:.32})},
  boom(){tone(155,27,.8,{w:'sine',v:.75});hiss(3400,80,.85,{v:.6,ty:'lowpass'});hiss(6500,1500,.12,{v:.24});for(let i=0;i<3;i++)hiss(1500-i*300,300,.07,{v:.14,at:.14+i*.1+Math.random()*.04})},
  alarm(){tone(1180,1180,.07,{w:'square',v:.075,lp:4200,r:0});tone(880,880,.08,{w:'square',v:.075,lp:4200,at:.085,r:0})},
  gold(){[0,2,3,5,7].forEach((n,i)=>{tone(pn(n),pn(n),.22,{w:'square',v:.05,lp:5200,at:i*.085,r:0});tone(pn(n,-1),pn(n,-1),.2,{v:.08,at:i*.085,r:0})});for(const n of[5,7,8])tone(pn(n),pn(n),.7,{v:.06,at:.44,r:0,vb:.006,vr:6});hiss(7000,10000,.6,{v:.04,at:.4})},
  kick(){hiss(400,3200,.13,{v:.2});tone(230,42,.32,{w:'sine',v:.65,at:.11});hiss(2200,260,.16,{v:.34,at:.11})},
  animal(i){const s=(a,b,d,at,lp,q=5,v=.24,o={})=>tone(a,b,d,{w:'sawtooth',v,lp,q,at,r:.04,...o});
    [()=>{s(180,330,.12,0,950);s(310,165,.15,.15,900)},()=>s(155,118,.8,0,560,4,.3,{vb:.02,vr:5,a:.06}),()=>{s(250,160,.09,0,900,7);s(260,150,.13,.15,900,7)},()=>{tone(1250,1750,.07,{v:.12});tone(1350,1900,.07,{v:.12,at:.11})},
     ()=>{s(500,780,.17,0,2000,4,.16);s(780,410,.32,.16,1900,4,.16)},()=>{s(330,170,.1,0,1000,3,.3);s(350,160,.12,.17,1000,3,.3)},()=>{for(let k=0;k<3;k++)s(330-k*12,270,.1,k*.14,1250,9,.2)},()=>{s(430,350,.13,0,1400,6);s(460,340,.18,.18,1400,6)},
     ()=>tone(420,250,.5,{v:.2,vb:.08,vr:9}),()=>{for(let k=0;k<3;k++)tone(270+k*50,470+k*70,.11,{v:.2,at:k*.15})}][i|0]?.()},
  slip(){tone(1150,210,.36,{w:'sine',v:.17,vb:.07,vr:23});hiss(2500,700,.18,{v:.06})},
  burp(){tone(98,56,.45,{w:'sawtooth',v:.45,vb:.13,vr:23,lp:640,lp2:260,q:7,r:.2})},
  flex(){tone(110,440,.9,{w:'sawtooth',v:.09,lp:300,lp2:3800});[0,2,3,5,7].forEach((n,i)=>tone(pn(n),pn(n),.5,{v:.06,at:.35+i*.1,r:0,vb:.006,vr:6}));hiss(3200,8000,1.3,{v:.06,a:.3})},
  coin(n=0){const f=pn(Math.min(14,n)+1);tone(f,f,.07,{w:'square',v:.055,lp:6500,r:0});tone(f*1.5,f*1.5,.24,{v:.1,at:.05,r:0});tone(f*3,f*3,.12,{w:'sine',v:.03,at:.05,r:0})},
  land(){tone(130,58,.08,{w:'sine',v:.2});hiss(1100,500,.05,{v:.3})},
  near(){hiss(900,4200,.14,{v:.34});tone(pn(4),pn(5),.12,{v:.07,at:.05,r:0})},
  tick(){hiss(2800,1900,.03,{v:.3});tone(1180,860,.045,{v:.1,r:0})},
  swish(){hiss(700,3000,.17,{v:.34})},
  count(){tone(pn(0),pn(0),.22,{v:.16,r:0});tone(pn(0),pn(0),.12,{w:'square',v:.05,lp:3800,r:0});tone(pn(0,-1),pn(0,-1),.2,{v:.14,r:0})},
  go(){for(const n of[0,3,5])tone(pn(n,-1),pn(n,-1),.6,{w:'sawtooth',v:.09,lp:700,lp2:5000,r:0});tone(pn(5),pn(5),.45,{v:.1,r:0});hiss(8000,3500,.8,{v:.12,ty:'highpass'});tone(120,40,.3,{w:'sine',v:.5})},
  win(){const m=[[0,0,.13],[0,.14,.13],[0,.28,.13],[4,.42,.34],[2,.78,.13],[4,.92,.13],[7,1.06,.9]],R=523.25,s=[0,2,4,5,7,9,11,12];for(const[n,at,d]of m){const f=R*2**(s[n]/12);tone(f,f,d+.08,{w:'sawtooth',v:.09,lp:900,lp2:3600,at,r:0});tone(f*.75,f*.75,d+.08,{w:'square',v:.04,lp:2600,at,r:0});tone(f*2,f*2,d,{v:.04,at,r:0})}for(const n of[0,4,7])tone(261.6*2**(n/12),261.6*2**(n/12),1.1,{v:.09,at:1.06,r:0});hiss(9000,5000,1.1,{v:.1,ty:'highpass',at:1.06});tone(110,45,.35,{w:'sine',v:.5,at:1.06})},
  lose(){[[466,440,.26],[440,415,.26],[415,392,.26],[392,330,1.1]].forEach(([a,b,d],i)=>tone(a*.75,b*.75,d+.05,{w:'sawtooth',v:.15,lp:700,lp2:1300,q:3,at:i*.32,r:0,vb:i===3?.035:0,vr:6}))}};
{const gap={jump:60,item:90,coin:28,boom:90,hit:60,alarm:120,crumble:80,land:90,win:3000,lose:3000,gold:500,go:900,tick:40,near:250},l={};for(const k in SFX){const f=SFX[k];SFX[k]=(...a)=>{const t=performance.now();if(t-(l[k]||-1e4)<(gap[k]||40))return;l[k]=t;f(...a)}}}
const buzz=ms=>{if(vib&&!BOT)try{navigator.vibrate&&navigator.vibrate(ms)}catch(e){}};

// ───────────────────────── Musik: wird live gespielt, keine Dateien ─────────────────────────
const NM={C:0,'C#':1,Db:1,D:2,'D#':3,Eb:3,E:4,F:5,'F#':6,Gb:6,G:7,'G#':8,Ab:8,A:9,'A#':10,Bb:10,B:11},mf=n=>440*2**((n-69)/12);
const mNote=s=>{const m=/^([A-G][#b]?)(\d)$/.exec(s);return NM[m[1]]+12*(+m[2]+1)},mLine=s=>{const o=[];for(const q of s.replace(/\|/g,' ').trim().split(/\s+/)){const[n,l]=q.split(':');o.push(n==='-'?0:[mNote(n),+l]);for(let i=1;i<+l;i++)o.push(0)}return o},
  mChord=s=>s.split(' ').map(c=>{const m=/^([A-G][#b]?)(.*)$/.exec(c);return{r:NM[m[1]],i:{'':[0,4,7],m:[0,3,7],7:[0,4,7,10],m7:[0,3,7,10]}[m[2]]}});
const mPart=(c,l)=>({c:mChord(c),l:mLine(l)});
const SONGS={
 h:{g:1.4,bpm:128,sw:.14,ord:'AABACB',base:36,kick:'x.......x.....x.',snare:'....x.......x...',hat:'x.x.x.x.x.x.x.xo',shk:1,bass:'r...o...5...o...',stab:'..x...x...x...x.',arp:'B C',lead:'pluck',ld:.1,
  A:mPart('C Am F G C Am Dm G','C5:2 -:1 E5:1 G5:2 -:2 A5:2 G5:2 E5:2 -:2|C5:2 -:1 E5:1 A5:2 -:2 G5:2 E5:2 C5:2 -:2|A4:2 -:1 C5:1 F5:2 -:2 E5:2 C5:2 A4:2 -:2|B4:2 D5:2 G5:2 -:2 F5:2 D5:2 B4:2 -:2|C5:2 -:1 E5:1 G5:2 -:2 C6:2 A5:2 G5:2 -:2|A5:2 G5:2 E5:2 -:2 C5:2 E5:2 A5:2 -:2|F5:3 E5:1 D5:4 F5:2 A5:2 G5:2 F5:2|D5:2 B4:2 G4:2 B4:2 G5:4 -:4'),
  B:mPart('F G Em Am F G C G','A5:6 G5:2 F5:4 C5:4|B5:6 A5:2 G5:4 D5:4|G5:4 B5:4 E5:6 -:2|C6:4 B5:2 A5:2 E5:4 -:4|A5:3 A5:1 C6:4 A5:2 G5:2 F5:4|G5:3 G5:1 B5:4 D6:4 B5:4|C6:2 G5:2 E5:2 G5:2 C6:4 E6:4|D6:2 B5:2 G5:2 B5:2 D5:4 -:4'),
  C:mPart('Am Em F C Am Em Dm G','E5:4 -:4 C5:4 -:4|B4:4 -:4 G4:4 -:4|A4:4 C5:4 F5:4 -:4|E5:6 D5:2 C5:4 -:4|E5:4 -:2 A5:2 C6:4 -:4|B5:4 -:2 G5:2 E5:4 -:4|F5:4 D5:4 A5:4 F5:4|G5:2 -:2 G5:2 -:2 B5:2 C6:2 D6:4')},
 r:{g:0.95,bpm:168,sw:0,ord:'AABACB',base:28,kick:'x..x..x.x..x..x.',snare:'....x.......x...',hat:'x.x.x.x.x.x.x.x.',bass:'r.r.r.r.r.r.r.o.',stab:'x.......x.......',arp:'C',lead:'gitarre',ld:.06,
  A:mPart('Em Em C D Em Em C B','E4:2 E4:1 G4:1 E4:2 A4:2 G4:2 E4:2 D4:2 E4:2|E4:2 E4:1 G4:1 B4:2 A4:2 G4:2 A4:2 G4:2 E4:2|C4:2 E4:2 G4:2 E4:2 C5:4 B4:2 G4:2|D4:2 F#4:2 A4:2 F#4:2 D5:4 C5:2 A4:2|E5:2 E5:1 G5:1 E5:2 A5:2 G5:2 E5:2 D5:2 E5:2|E5:2 E5:1 G5:1 B5:2 A5:2 G5:4 F#5:4|E5:4 C5:4 G5:4 E5:4|D#5:4 F#5:4 B5:6 -:2'),
  B:mPart('G D Am C G D C B','B5:6 A5:2 G5:4 D5:4|A5:6 F#5:2 D5:4 A4:4|C6:6 B5:2 A5:4 E5:4|G5:4 E5:4 C5:4 E5:4|D5:2 G5:2 B5:4 B5:2 A5:2 G5:4|A5:2 B5:2 A5:4 F#5:4 D5:4|E5:4 G5:4 C6:4 B5:2 A5:2|B5:8 D#5:4 F#5:4'),
  C:mPart('Em G A C Am C B B','E4:3 G4:3 B4:2 E5:4 -:4|D5:3 B4:3 G4:2 D4:4 -:4|E4:3 A4:3 C#5:2 E5:4 -:4|G4:3 C5:3 E5:2 G5:4 -:4|A4:2 C5:2 E5:2 A5:2 G5:4 E5:4|G4:2 C5:2 E5:2 G5:2 F#5:4 E5:4|D#5:2 F#5:2 B5:2 F#5:2 D#5:2 F#5:2 B5:4|B5:1 B5:1 B5:1 B5:1 B5:2 -:2 D#6:2 -:2 F#5:2 -:2')},
 c:{g:0.95,bpm:146,sw:0,ord:'AABAAB',base:26,kick:'x...x.x.x...x.x.',snare:'....x.......x..x',hat:'x.x.x.x.x.x.x.x.',bass:'r.rr..r.r.rr..o.',stab:'x.......x.......',arp:'',lead:'gitarre',ld:.055,
  A:mPart('Dm Bb F C Dm Bb F A','D5:2 F5:2 A5:3 G5:1 F5:2 E5:2 D5:4|D5:2 F5:2 Bb5:3 A5:1 G5:2 F5:2 D5:4|C5:2 F5:2 A5:3 G5:1 A5:2 G5:2 F5:4|E5:2 G5:2 C6:3 Bb5:1 G5:2 E5:2 C5:4|A5:4 F5:2 A5:2 D6:6 -:2|D6:4 Bb5:2 D6:2 F5:4 Bb5:4|C6:4 A5:2 C6:2 F5:4 A5:4|A5:2 C#6:2 E6:4 C#6:4 A5:4'),
  B:mPart('Gm Dm C F Gm Dm A A','G5:2 Bb5:2 D6:4 Bb5:2 G5:2 D5:4|F5:2 A5:2 D6:4 A5:2 F5:2 D5:4|E5:2 G5:2 C6:4 G5:2 E5:2 C5:4|F5:2 A5:2 C6:4 A5:2 F5:2 C5:4|Bb5:3 Bb5:1 A5:2 G5:2 D6:6 -:2|A5:3 A5:1 G5:2 F5:2 D6:6 -:2|C#6:2 A5:2 E5:2 A5:2 C#6:2 E6:2 A5:4|A5:1 A5:1 A5:1 A5:1 A5:2 -:2 C#6:2 -:2 E6:2 -:2')},
 d:{g:1.3,bpm:146,sw:.1,ord:'AABAAB',base:26,kick:'x.......x.......',snare:'....c.......c...',hat:'..x...x...x...x.',shk:1,bass:'r...o...r...o...',stab:'..x...x...x...x.',arp:'A B',lead:'glocke',ld:.11,ec:1,
  A:mPart('Dm Bb F C Dm Bb F A','D5:2 -:2 A5:2 -:2 F5:2 -:2 A5:2 -:2|D5:2 -:2 Bb5:2 -:2 F5:2 -:2 Bb5:2 -:2|C5:2 -:2 A5:2 -:2 F5:2 -:2 C6:2 -:2|E5:2 -:2 G5:2 -:2 C6:2 -:2 G5:2 -:2|F5:2 -:2 A5:2 -:2 D6:4 C6:2 A5:2|F5:2 -:2 Bb5:2 -:2 D6:4 C6:2 Bb5:2|A5:2 -:2 C6:2 -:2 C6:4 A5:2 F5:2|E5:2 -:2 A5:2 -:2 C#6:2 -:2 E6:2 -:2'),
  B:mPart('Gm Dm C F Gm Dm A A','Bb5:6 A5:2 G5:4 D5:4|A5:6 G5:2 F5:4 D5:4|G5:6 F5:2 E5:4 C5:4|A5:6 G5:2 F5:4 C5:4|G5:3 Bb5:3 D6:2 Bb5:3 G5:3 D5:2|F5:3 A5:3 D6:2 A5:3 F5:3 D5:2|E5:3 A5:3 C#6:2 A5:3 E5:3 C#5:2|E5:2 -:2 A5:2 -:2 C#6:2 -:2 E6:2 -:2')}};
const MUS={s:null,k:'',g:'',st:0,nx:0,lv:0,on:0,out:null,lpf:null,ec:null,duck:null,tr:0,was:0};
function musInit(){const c=AC;MUS.lpf=c.createBiquadFilter();MUS.lpf.type='lowpass';MUS.lpf.frequency.value=16000;MUS.lpf.connect(MB);MUS.out=c.createGain();MUS.out.connect(MUS.lpf);MUS.duck=c.createGain();MUS.duck.connect(MUS.out);const d=c.createDelay(1),f=c.createGain(),l=c.createBiquadFilter();d.delayTime.value=.36;f.gain.value=.34;l.type='lowpass';l.frequency.value=2600;MUS.ec=c.createGain();MUS.ec.gain.value=.4;MUS.ec.connect(d);d.connect(l);l.connect(f);f.connect(d);l.connect(MUS.duck);MUS.dl=d;MUS.s=null}
function mo(w,n,t,d,v,o={}){const s=AC.createOscillator(),g=AC.createGain(),a=o.a||.005;s.type=w;s.frequency.value=mf(n+MUS.tr);if(o.dt)s.detune.value=o.dt;g.gain.setValueAtTime(.0001,t);g.gain.linearRampToValueAtTime(v,t+a);if(o.pl)g.gain.exponentialRampToValueAtTime(.0004,t+Math.max(d,a+.02));else{g.gain.setValueAtTime(v,Math.max(t+a,t+d-(o.rl||.04)));g.gain.linearRampToValueAtTime(.0001,t+Math.max(d,a+.02))}let q=s;
  if(o.lp){const f=AC.createBiquadFilter();f.type='lowpass';f.Q.value=o.q||1;if(o.fa){f.frequency.setValueAtTime(o.lp*.25,t);f.frequency.linearRampToValueAtTime(o.lp,t+o.fa)}else f.frequency.setValueAtTime(o.lp,t);if(o.lp2)f.frequency.exponentialRampToValueAtTime(o.lp2,t+Math.max(d,.06));s.connect(f);q=f}
  if(o.vb&&d>.3){const l=AC.createOscillator(),m=AC.createGain();l.frequency.value=5.6;m.gain.setValueAtTime(0,t);m.gain.linearRampToValueAtTime(o.vb,t+.3);l.connect(m);m.connect(s.detune);l.start(t);l.stop(t+d+.02)}
  q.connect(g);g.connect(o.to||MUS.duck);if(o.ec)g.connect(MUS.ec);s.start(t);s.stop(t+d+.03)}
function mn(ty,f0,f1,t,d,v,q=1){const s=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();s.buffer=NB;s.loop=true;f.type=ty;f.Q.value=q;f.frequency.setValueAtTime(f0,t);if(f1!==f0)f.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0004,t+d);s.connect(f);f.connect(g);g.connect(MUS.out);s.start(t,Math.random()*1.7);s.stop(t+d+.02)}
const mKick=(t,v=.4)=>{const s=AC.createOscillator(),g=AC.createGain();s.frequency.setValueAtTime(165,t);s.frequency.exponentialRampToValueAtTime(46,t+.11);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0005,t+.24);s.connect(g);g.connect(MUS.out);s.start(t);s.stop(t+.26);mn('bandpass',1700,700,t,.028,v*.5,.8)},
  mSnare=(t,v=.26)=>{mn('bandpass',2100,1500,t,.15,v,.8);mn('highpass',5200,5200,t,.09,v*.5);const s=AC.createOscillator(),g=AC.createGain();s.type='triangle';s.frequency.setValueAtTime(230,t);s.frequency.exponentialRampToValueAtTime(150,t+.08);g.gain.setValueAtTime(v*.8,t);g.gain.exponentialRampToValueAtTime(.0005,t+.1);s.connect(g);g.connect(MUS.out);s.start(t);s.stop(t+.12)},
  mClap=(t,v=.24)=>{for(const d of[0,.011,.023])mn('bandpass',1500,1300,t+d,d>.02?.15:.02,v,1.4)};
const LEAD={pluck(n,t,d,v,h){mo('square',n,t,Math.min(d,.26),v*.62,{pl:1,lp:4200,lp2:900,ec:1});mo('triangle',n+12,t,Math.min(d,.2),v*.4,{pl:1});if(h)mo('square',n+h,t,Math.min(d,.24),v*.3,{pl:1,lp:3000,lp2:900})},
  gitarre(n,t,d,v,h){for(const q of[-9,9])mo('sawtooth',n,t,d*.94,v,{dt:q,lp:3100,lp2:1700,q:1.5,vb:9});mo('square',n-12,t,d*.94,v*.5,{lp:1200});if(h)mo('sawtooth',n+h,t,d*.94,v*.55,{lp:2400})},
  brass(n,t,d,v,h){for(const q of[-6,6])mo('sawtooth',n,t,d*.86,v,{dt:q,lp:3600,lp2:1500,fa:.045,q:1.2,a:.012,vb:8});if(h)mo('sawtooth',n+h,t,d*.86,v*.7,{lp:2800,lp2:1400,fa:.045,a:.012})},
  synth(n,t,d,v,h){for(const q of[-11,0,11])mo('sawtooth',n,t,d*.92,v*.7,{dt:q,lp:3400,lp2:1900,q:2,ec:1,a:.01,vb:10});if(h)mo('square',n+h,t,d*.9,v*.35,{lp:2200,ec:1})},
  glocke(n,t,d,v,h){mo('sine',n,t,Math.max(.4,d),v,{pl:1,ec:1});mo('sine',n+19,t,.18,v*.28,{pl:1});mo('triangle',n+12,t,.22,v*.3,{pl:1,ec:1});if(h)mo('sine',n+h,t,.35,v*.4,{pl:1})}};
// ein Sechzehntel spielen: lv 0 Warteraum (gedämpft), 1 normal, 2 Endspurt
function mStep(st,t,u){const S=MUS.s,lv=MUS.lv,on=st>>7,P=S[S.ord[on%S.ord.length]],pk=S.ord[on%S.ord.length],bar=st>>4&7,s=st&15,c=P.c[bar],fill=bar===7&&s>=12,brk=pk==='C',R=S.base+((c.r-S.base%12)+12)%12;
  if(lv){if(s===0&&bar===0)mn('highpass',6500,4200,t,1.5,.13);
    if(S.kick[s]==='x'&&!(brk&&bar<4&&S.pump)){mKick(t,s%4?.28:.38);if(S.pump){const g=MUS.duck.gain;g.setValueAtTime(.42,t);g.linearRampToValueAtTime(1,t+u*3.2)}}
    if(fill)mSnare(t,.11+(s-12)*.045);else if(S.snare[s]==='x')mSnare(t,s%4?.12:.25);else if(S.snare[s]==='c')mClap(t);
    const h=S.hat[s];if(h==='x')mn('highpass',8200,8200,t,.04,s%4?.055:.085);else if(h==='o')mn('highpass',7200,7200,t,.16,.075);if(S.shk&&s%2)mn('bandpass',6200,6200,t,.03,.035,2);if(lv>1&&s%4===2)mn('highpass',9000,9000,t,.05,.1)}
  else if(s%8===4)mn('highpass',7000,7000,t,.05,.04);
  const b=S.bass[s];if(b!=='.'){const iv={r:0,o:12,5:7,3:c.i[1],6:9}[b];const n=R+iv,d=S.lead==='gitarre'?u*1.7:u*(S.pump?1.6:2.3);mo(S.lead==='gitarre'?'sawtooth':'square',n,t,d,.085,{lp:S.lead==='gitarre'?1500:1300,lp2:420,q:2.5,rl:.02});mo('triangle',n,t,d,.12,{rl:.02});mo('triangle',n+12,t,d,.085,{lp:1800,rl:.02})}
  const vo=c.i.map(i=>{let n=60+c.r+i;while(n>70)n-=12;return n});
  if(S.stab==='pad'){if(s===0)for(const n of vo)for(const q of[-8,8])mo('sawtooth',n,t,u*15.6,.03,{dt:q,lp:1300,lp2:2400,a:.09,rl:.12})}
  else if(S.stab[s]==='x'){if(S.lead==='gitarre'){for(const n of[R+12,R+19,R+24])mo('sawtooth',n,t,u*(s?7:7.4),.038,{lp:2300,lp2:1100,dt:(n%3)*5-5})}else for(const n of vo)mo(S.lead==='brass'?'square':'triangle',n+(S.lead==='pluck'?12:0),t,u*1.1,S.lead==='brass'?.05:.1,{pl:1,lp:3600})}
  if(S.arp.includes(pk)){const q=vo.concat(vo.map(n=>n+12)),pt=[0,2,4,5,3,2,4,1],n=q[pt[s%8]%q.length]+12;mo('square',n,t,u*1.5,lv?.036:.02,{pl:1,lp:3400,lp2:1000,ec:S.ec})}
  const l=P.l[bar*16+s];if(l&&lv){const second=on%S.ord.length===1,h=second||lv>1?-[3,4,5].find(q=>c.i.includes(((l[0]-q-c.r)%12+12)%12))||0:0;LEAD[S.lead](l[0],t,l[1]*u,S.ld*1.7,h)}}
const mFinal=()=>{try{if(MIX)return mode===71&&me.sg>=MXN-1;if(RUN)return me.x>RL.len-1700;return isRace()?me.y>mode*10-5000:mode===1?!me.out&&me.y-lavaY()<330&&now>roundStart+8:false}catch(e){return false}};
function mWant(){if(mus==='0'||!playing||document.hidden)return null;if(mus==='a'&&adminId()!==Net.id)return null;const g=gOf(mode),k=g===2?(RUN?'c':'d'):'hr'[g],w=winInfo;if(!waitGo&&now<roundStart&&!w)return null;if(w||roundOver)return w&&now-w.start>3.2?{k,g,lv:0}:null;return{k,g,lv:waitGo?0:mFinal()?2:1}}
function mTick(){if(!AC||!MB)return;let w=null;try{w=mWant()}catch(e){}const t=AC.currentTime,open=$('#pause').classList.contains('open');
  if(!w){if(MUS.on){MUS.on=0;MB.gain.cancelScheduledValues(t);MB.gain.setTargetAtTime(0,t,.09)}MUS.s=null;MUS.g='';return}
  const live=w.lv>0,nu=!MUS.s||MUS.g!==w.g||live!==MUS.was;
  if(nu){MUS.g=w.g;MUS.was=live;MUS.s=SONGS[w.k];MUS.k=w.k;MUS.st=0;MUS.lv=w.lv;MUS.tr=0;MUS.nx=t+.06;MUS.dl.delayTime.setTargetAtTime(45/MUS.s.bpm,t,.01);MUS.on=0}
  if(!MUS.on){MUS.on=1;MB.gain.cancelScheduledValues(t);MB.gain.setTargetAtTime(.4*MUS.s.g,t,.05)}else MB.gain.setTargetAtTime(.4*MUS.s.g,t,.2);
  MUS.lpf.frequency.setTargetAtTime(!live?750:open?900:16000,t,live&&!open?.05:.12);if(MUS.nx<t-.3)MUS.nx=t+.05;
  let i=0;while(MUS.nx<t+.24&&i++<24){if(!(MUS.st&15)){if(MUS.k!==w.k){MUS.k=w.k;MUS.s=SONGS[w.k]}MUS.lv=w.lv;MUS.tr=w.lv>1?2:0}const u=15/(MUS.s.bpm*(MUS.lv>1?1.1:1)),sw=MUS.s.sw*u;try{mStep(MUS.st,MUS.nx+(MUS.st%2?sw:0),u)}catch(e){}MUS.nx+=u;MUS.st++}}
setInterval(mTick,75);
