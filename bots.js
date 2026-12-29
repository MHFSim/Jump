// ───────────────────────── Computergegner: jeder ist ein vollwertiger Spieler in einem unsichtbaren zweiten Spielfeld ─────────────────────────
const BNAMES=['Knödel','Gurke','Flummi','Zwetschke','Pogo','Bumsti','Krapfen','Mops','Gummi','Wuschel','Pfiffi','Radi'];
const LEVELS=[.3,.62,.95];
let botN=clamp(+store.get('hbn',3)|0,0,5),botS=clamp(+store.get('hbs',1)|0,0,2),botF=store.get('hbfr','0')==='1';
const Bots={list:[],acc:0,
  is(id){return this.list.some(b=>b.id===id)},
  want(){return Net.kind==='solo'?botN:Net.kind==='host'&&botF?Math.min(botN,MAXP-1-Net.conns.size):0},
  fill(){const n=this.want();while(this.list.length>n)this.drop();while(this.list.length<n)this.add()},
  add(){const used=new Set(this.list.map(b=>b.name)),free=BNAMES.filter(n=>!used.has(n)&&n!==me.name),sk=new Set([me.skin,...this.list.map(b=>b.skin)]);let skin;do skin=Math.random()*24|0;while(sk.has(skin));
    const b={id:rid('b'),name:pick(free),skin,col:Math.random()*12|0,api:null,s:clamp(LEVELS[botS]+(Math.random()-.5)*.16,.1,1)};
    const f=document.createElement('iframe');f.setAttribute('aria-hidden','true');f.tabIndex=-1;f.style.cssText='position:fixed;left:-2000px;top:0;width:390px;height:844px;border:0;visibility:hidden;pointer-events:none';
    f.name='letsjumpbot';b.f=f;f.addEventListener('load',()=>{if(!this.list.includes(b))return;try{b.api=f.contentWindow.BOTAPI;b.api.start(mode,round,Net.sd,clkOff)}catch(e){this.kill(b)}});
    window.botCfg=window.botCfg||{};window.botCfg[b.id]={id:b.id,name:b.name,skin:b.skin,col:b.col,s:b.s,lang:LANG,hub:(from,m)=>Net.hub(from,m),isBot:id=>this.is(id)};
    f.dataset.id=b.id;this.list.push(b);if(location.protocol==='file:')f.srcdoc=SRC0;else f.src=location.pathname+'?bot=1';document.body.appendChild(f)},
  kill(b){const i=this.list.indexOf(b);if(i<0)return;this.list.splice(i,1);b.f.remove();delete window.botCfg[b.id];if(Net.kind)Net.hub(b.id,{t:'bye',f:b.id})},
  drop(){this.kill(this.list[this.list.length-1])},
  clear(){while(this.list.length){const b=this.list.pop();b.f.remove();delete window.botCfg[b.id]}},
  ready(){return this.list.every(b=>b.api)},
  // 30-mal pro Sekunde, abwechselnd, damit es auch mit fünf Gegnern flüssig bleibt
  tick(dt){this.acc++;this.list.forEach((b,i)=>{if(b.api&&(this.acc+i)%2===0)try{b.api.tick()}catch(e){b.err=(b.err||0)+1;window.botErr=e;if(b.err>60)this.kill(b)}})}
};
// ---- im unsichtbaren Spielfeld: so denkt ein Computergegner
let bMiss=0,bAct=0,bItem=0,bLazy=false,bUp=false,bSk=.6,bSkT=0;
function botSkill(){if(now<bSkT)return bSk;bSkT=now+1;let best=null;const pr=p=>MIX?(p===me?mxP():p.mp||0):RUN?(p===me?p.x:p.rx):(p===me?p.y:p.ry);
  for(const o of others.values())if(o.in&&!BOT.isBot(o.id)){const v=pr(o);if(best===null||v>best)best=v}
  let s=BOT.s;if(best!==null&&BOT.s<.85){const d=pr(me)-best;if(d>0)s-=.45*Math.min(1,d/4000);else s+=.25*Math.min(1,-d/5000)}return bSk=clamp(s,.05,1)}
function botThink(){const p=me,s=botSkill();if(p.stuck&&Math.random()<.02+.03*s)p.stuck.n--;
  if(MIX&&p.mxl)return;if(RUN)botRun(p,s);else botHop(p,s);if(now<bAct)return;bAct=now+(BOT.s<.45?1.1:.45)+Math.random()*(1.9-s);if(now<roundStart+3.5)return;
  if(p.item){if(!bItem)bItem=now+.6+Math.random()*(4-2.6*s);else if(now>=bItem){bItem=0;act('item');return}}else bItem=0;
  if(nearest(95)&&Math.random()<.35+.4*s){act('punch');return}
  if(!RUN&&Math.random()<.1+.22*s){const t=nearest(420);if(t){act(Math.random()<.35?'spit':'shoot');return}}
  if(Math.random()<.018&&nearest(500))doTaunt(Math.random()*TAUNTS.length|0)}
function botRun(p,s){if(p.rsT>0)return;const ci=Math.floor(p.x/600),v=195*(has(p,'slow')?.55:1);let j=0;
  if(p.gnd||p.jumps===0){if(rH(p.x+34)>p.y+8)j=1;if(rGap(p.x)||p.y>rH(p.x)+3)for(let i=ci;i<=ci+1;i++)for(const q of rChunk(i).plats)if(Math.abs(p.y-q.y)<2&&p.x>q.x+q.w/2-10&&p.x<q.x+q.w/2+14)j=1;
   for(let i=Math.max(0,ci-1);i<=ci+1;i++){const c=rChunk(i);for(const g of c.gaps)if(g[0]-p.x<26&&g[0]-p.x>-10)j=1;for(const q of c.spk)if(q-p.x<62&&q-p.x>0)j=1;for(const q of c.saws)if(q.y<c.hb+60&&q.x-p.x<82&&q.x>p.x)j=1;for(const e of c.en){if((rsq.get(e.id)||0)>now)continue;const[ex,ey]=enPos(e);if(ey<c.hb+60&&ex-p.x<78&&ex>p.x)j=1}for(const t of c.tropf)if(t.s===3&&t.x-p.x<60&&t.x>p.x)j=1;for(const q of c.storm)if(q.x-p.x<60&&q.x>p.x&&q.s===2)j=1}
   for(const b of rBalls)if(b.y<p.y+60&&b.x-p.x<130&&b.x>p.x)j=1;for(const b of rFass)if(b.x-p.x<120&&b.x>p.x)j=1}
  else if(p.jumps<2&&p.vy<-60){const gh=rH(p.x),pf=[];for(let i=ci;i<=ci+1;i++)for(const q of rChunk(i).plats)pf.push(q);const lt=y=>(p.vy+Math.sqrt(Math.max(0,p.vy*p.vy+3600*(p.y-y))))/1800,lx=p.x+v*lt(gh),onP=pf.some(q=>p.y>q.y&&Math.abs(p.x+v*lt(q.y)-q.x)<q.w/2+2);
   if(!onP){if((rGap(lx-10)||rGap(lx+2))&&p.y<gh+60)j=1;for(let i=ci;i<=ci+1;i++){const c=rChunk(i);for(const q of c.spk)if(Math.abs(q-lx)<34&&p.y<c.hb+62)j=1;for(const q of c.saws)if(q.y<c.hb+60&&Math.abs(q.x-lx)<50&&p.y<c.hb+80)j=1}}}
  if(j&&now>=bMiss){if(Math.random()<(1-s)*.13){bMiss=now+.4;return}runJump()}}
function botHop(p,s){const up=p.vy>0;if(up&&!bUp)bLazy=Math.random()<(1-s)*.62;bUp=up;
  const ap=up?p.y+p.vy*p.vy/(2*G):p.y;let b=null,bs=-1e9;const r0=Math.max(1,Math.floor((p.y-200)/ROW)),im=has(p,'rev')?-1:1;
  for(let r=r0;r<r0+9;r++)for(const q of rowOf(r).list){if(q.y>ap-8||(broken.get(q.id)||0)>now)continue;const h=ap-q.y,tf=Math.sqrt(Math.max(0,2*h/G))+(up?p.vy/G:0),dx=Math.max(0,Math.abs(wdx(platX(q,T+tf),p.x))-q.w/2-4);if(dx>tf*285)continue;const sc=(bLazy?-Math.abs(q.y-p.y+30):q.y+(q.type==='s'?90:0))-dx*.1;if(sc>bs){bs=sc;b=q}}
  if(b){const h=ap-b.y,tf=Math.sqrt(Math.max(0,2*h/G))+(up?p.vy/G:0),d=wdx(platX(b,T+Math.min(tf,.7)),p.x);inputX=Math.abs(d)<5?0:im*clamp(d/26,-1,1)}else inputX=0}
if(BOT)window.BOTAPI={handle(m){if(m.t==='end')return;handle(m)},tick(){frame(performance.now())},
  start(md,rd,sd,off){clkOff=off;Net.code='bot';Net.sd=sd;me.skin=BOT.skin;me.col=me.ci=BOT.col;me.name=BOT.name;nameEl.value=BOT.name;ctl='touch';mode=md;round=rd||1;roundOver=false;winInfo=null;startGame()},
  shift(ms){clkOff-=ms},get me(){return me},get st(){return{playing,waitGo,round,mode,x:me.x,y:me.y,now}}};
