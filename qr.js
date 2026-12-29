// ───────────────────────── QR-Code (Version 3, Stufe L, bis 53 Zeichen) – ohne fremde Bibliothek ─────────────────────────
function qrMatrix(txt){const N=29,m=Array.from({length:N},()=>Array(N).fill(null)),d=[...new TextEncoder().encode(txt)];if(d.length>53)return null;
  const bits=[],put=(v,n)=>{for(let i=n-1;i>=0;i--)bits.push(v>>i&1)};put(4,4);put(d.length,8);for(const b of d)put(b,8);put(0,Math.min(4,440-bits.length));while(bits.length%8)bits.push(0);
  const cw=[];for(let i=0;i<bits.length;i+=8)cw.push(parseInt(bits.slice(i,i+8).join(''),2));for(let i=0;cw.length<55;i++)cw.push(i%2?17:236);
  const ex=[],lg=[];let x=1;for(let i=0;i<255;i++){ex[i]=x;lg[x]=i;x<<=1;if(x>255)x^=285}const mul=(a,b)=>a&&b?ex[(lg[a]+lg[b])%255]:0;
  let g=[1];for(let i=0;i<15;i++){const h=Array(g.length+1).fill(0);g.forEach((c,j)=>{h[j]^=c;h[j+1]^=mul(c,ex[i])});g=h}
  const r=[...cw,...Array(15).fill(0)];for(let i=0;i<55;i++){const c=r[i];if(c)for(let j=1;j<16;j++)r[i+j]^=mul(g[j],c)}const all=[...cw,...r.slice(55)];
  const fin=(a,b)=>{for(let i=-1;i<8;i++)for(let j=-1;j<8;j++){const y=a+i,z=b+j;if(y<0||z<0||y>=N||z>=N)continue;const e=Math.max(Math.abs(i-3),Math.abs(j-3));m[y][z]=e===3||e<2?1:0}};fin(0,0);fin(0,N-7);fin(N-7,0);
  for(let i=-2;i<3;i++)for(let j=-2;j<3;j++)m[22+i][22+j]=Math.max(Math.abs(i),Math.abs(j))===1?0:1;for(let i=8;i<N-8;i++)m[6][i]=m[i][6]=i%2?0:1;m[N-8][8]=1;
  const f=0x77C4,F=i=>f>>i&1;for(let i=0;i<15;i++){const v=F(i);if(i<6)m[i][8]=v;else if(i<8)m[i+1][8]=v;else m[N-15+i][8]=v;if(i<8)m[8][N-1-i]=v;else if(i<9)m[8][7]=v;else m[8][14-i]=v}m[N-8][8]=1;
  let k=0,up=true;for(let c=N-1;c>0;c-=2){if(c===6)c--;for(let i=0;i<N;i++){const y=up?N-1-i:i;for(const z of[c,c-1])if(m[y][z]===null){const b=k<560?all[k>>3]>>(7-k%8)&1:0;k++;m[y][z]=b^((y+z)%2===0?1:0)}}up=!up}return m}
function qrDraw(cv,txt){const m=qrMatrix(txt),c=cv.getContext('2d'),s=8,q=3;cv.width=cv.height=(29+q*2)*s;c.fillStyle='#fff';c.fillRect(0,0,cv.width,cv.height);c.fillStyle='#000';if(m)m.forEach((r,y)=>r.forEach((v,x)=>{if(v)c.fillRect((x+q)*s,(y+q)*s,s,s)}))}
