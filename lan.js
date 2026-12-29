// ───────────────────────── Netz: alles lokal. Ein Handy ist der Server (WLAN oder Hotspot), ohne Internet ─────────────────────────
const NETV=2, LANB=!BOT&&window.LANB||null, WEBG=!BOT&&!LANB&&location.protocol==='http:'&&!window.NOLAN;
const rid=p=>p+Math.random().toString(36).slice(2,9);
const Net={id:BOT?BOT.id:rid('p'),kind:'',code:null,sd:0,ok:true,opener:false,ip:'',port:0,conns:new Map(),try:0,ws:null,want:null,
  time(){return dnow()},
  start(){if(BOT)return;if(LANB)LANB.search(true);else if(WEBG){const f=()=>{if(!playing)fetch('/info',{cache:'no-store'}).then(r=>r.json()).then(d=>beacon(location.hostname,+location.port||80,d)).catch(()=>{});};f();setInterval(f,1500)}lobbyUI()},
  // allein gegen Computergegner
  solo(){this.close();this.kind='solo';this.opener=true;this.code='solo';this.sd=1+Math.random()*9e5|0},
  // eigenes Spiel für andere öffnen; liefert '' oder den Grund, warum es nicht geht
  host(){this.close();if(!LANB)return 'app';let r;try{r=JSON.parse(LANB.host())}catch(e){return 'fehler'}if(!r.ip){LANB.stop();return 'wlan'}
    this.kind='host';this.opener=true;this.ip=r.ip;this.port=r.port;this.code=codeOf(r.ip,r.port);this.sd=1+Math.random()*9e5|0;return ''},
  // einem gefundenen Spiel beitreten
  join(ip,port){this.close();this.kind='guest';this.opener=false;this.ip=ip;this.port=port;this.try=0;this.want=performance.now();this.link();lobbyUI()},
  link(){const g=this.gen=(this.gen||0)+1,me2=this;if(LANB){LANB.join(this.ip,this.port,g);return}
    const w=this.ws=new WebSocket('ws://'+this.ip+':'+this.port+'/ws');w.onopen=()=>lanOpen(g);w.onmessage=e=>lanText(g,e.data);w.onclose=()=>{if(me2.ws===w)lanClosed(g,'nicht erreichbar')}},
  raw(s){if(this.kind==='host')LANB.send(s);else if(this.kind==='guest'){if(LANB)LANB.send(s);else if(this.ws&&this.ws.readyState===1)this.ws.send(s)}},
  send(m){if(MIX&&m.sg==null)m.sg=me.sg|0;if(!this.code&&!BOT)return;m.f=this.id;if(BOT){BOT.hub(this.id,m);return}if(this.kind==='guest')this.raw(JSON.stringify(m));else this.hub(this.id,m)},
  // Verteiler auf dem Handy des Gastgebers: ich, Computergegner und die anderen Handys
  hub(from,m){for(const b of Bots.list)if(b.id!==from&&b.api)try{b.api.handle(m)}catch(e){}if(from!==this.id)handle(m);if(this.kind==='host'&&this.conns.size)this.raw(JSON.stringify(m))},
  close(){const k=this.kind;if(!k)return;if(k==='host'){this.send({t:'end'});LANB.stop()}else if(k==='guest'){try{this.send({t:'bye'})}catch(e){}const w=this.ws;this.ws=null;if(LANB)LANB.leave();else if(w)w.close()}
    this.gen=(this.gen||0)+1;Bots.clear();this.kind='';this.code=null;this.opener=false;this.want=null;this.conns.clear();others.clear();lobbyUI()}
};
const codeOf=(ip,port)=>String(+ip.split('.')[3]||0).padStart(3,'0')+((port-47800)%10);
// ---- Mitspieler: Verbindung steht, Nachricht kommt, Verbindung weg
function lanOpen(g){if(g!==Net.gen||Net.kind!=='guest')return;Net.try=0;Net.code=codeOf(Net.ip,Net.port);Net.raw(JSON.stringify({t:'hi',f:Net.id,v:NETV,n:me.name}))}
function lanText(g,s){if(g!==Net.gen||s.length>6000)return;let m;try{m=JSON.parse(s)}catch(e){return}if(!m||typeof m!=='object')return;
  if(m.t==='ok'){if(m.to!==Net.id)return;if(m.v!==NETV){Net.close();leaveGame();toast('Ihr habt verschiedene Versionen. Bitte beide aktualisieren.');return}
    const neu=Net.want;Net.want=null;Net.sd=num(m.sd)|0;if(neu){mode=num(m.md)|0;round=0;roundOver=false;winInfo=null;if(gOf(mode)!==game)setGame(gOf(mode));friends(false);startGame()}return}
  if(m.t==='voll'&&m.to===Net.id){Net.close();toast('Dieses Spiel ist schon voll.');return}
  if(m.t==='end'){Net.close();if(playing)leaveGame();toast('Der Gastgeber hat das Spiel beendet.');return}
  handle(m)}
function lanClosed(g,why){if(g!==Net.gen||Net.kind!=='guest')return;if(why==='voll'){Net.close();toast('Dieses Spiel ist schon voll.');return}
  if(Net.try++<5){setTimeout(()=>{if(g===Net.gen&&Net.kind==='guest')Net.link()},600+Net.try*300);return}
  const war=playing;Net.close();if(war)leaveGame();toast(war?'Verbindung zum Gastgeber verloren.':'Nicht erreichbar. Seid ihr im selben WLAN?')}
// ---- Gastgeber: Nachricht von einem anderen Handy
function hostText(c,s){if(Net.kind!=='host'||s.length>6000)return;let m;try{m=JSON.parse(s)}catch(e){return}if(!m||typeof m!=='object')return;const id=str(m.f,64);if(!id||id===Net.id||Bots.is(id))return;
  if(m.t==='hi'){if(Net.conns.size>MAXP-1||num(m.v)!==NETV&&0){Net.raw(JSON.stringify({t:'voll',to:id}));return}Net.conns.set(c,id);while(Net.conns.size+Bots.list.length>MAXP-1&&Bots.list.length)Bots.drop();
    Net.raw(JSON.stringify({t:'ok',to:id,v:NETV,sd:Net.sd,md:mode}));sendState();return}
  if(!Net.conns.has(c))return;for(const b of Bots.list)if(b.api)try{b.api.handle(m)}catch(e){}handle(m)}
function hostLeft(c){const id=Net.conns.get(c);if(!id)return;Net.conns.delete(c);const m={t:'bye',f:id};Net.hub(id,m)}
// Ereignisse aus der App, gebündelt
window.lanEv=a=>{for(const e of a)try{if(e[0]==='t')hostText(e[1],e[2]);else if(e[0]==='l')hostLeft(e[1]);else if(e[0]==='o')lanOpen(e[1]);else if(e[0]==='m')lanText(e[1],e[2]);else if(e[0]==='c')lanClosed(e[1],e[2]);else if(e[0]==='f')beacon(e[1],0,JSON.parse(e[2]))}catch(x){}};
