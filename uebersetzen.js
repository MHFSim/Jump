// Baut die Übersetzung ein: jeder deutsche Text im Spiel wird zu L('deutsch','englisch')
const fs=require('fs'),{parse}=require(process.env.ACORN||'acorn');const T=new Map();
for(const l of fs.readFileSync('texte.txt','utf8').split('\n')){if(!l||l[0]==='#')continue;const p=l.split('¦');if(p.length!==3)throw Error('Zeile: '+l);if(p[1]==='!')T.set(p[0],null);else T.set(p[0],[p[1]||p[0],p[2]])}
const h=fs.readFileSync(0,'utf8'),a=h.lastIndexOf('<script>')+8,b=h.lastIndexOf('</script>');let s=h.slice(a,b);const E=[],offen=new Map(),da=new Set();
const walk=(n,p)=>{if(n.type==='Literal'&&typeof n.value==='string'&&!(p.type==='Property'&&p.key===n&&!p.computed)&&p.type!=='ExpressionStatement'){const v=n.value;const cmp=p.type==='BinaryExpression'&&/^[!=]==?$/.test(p.operator);
  if(T.has(v)&&!cmp&&!(p.type==='CallExpression'&&/^(get|set|querySelector|getElementById|addEventListener)$/.test(p.callee.property?.name||p.callee.name||''))){da.add(v);const t=T.get(v);if(t){E.push([n.start,n.end,"_t("+JSON.stringify(t[0])+","+JSON.stringify(t[1])+")"])}}
  else if(/[ÄÖÜäöüß]/.test(v)||(/[A-ZÄÖÜ]{3}/.test(v)&&!/[:|\d][A-G]|px |^M|^[A-D]+$|svg/.test(v)))offen.set(v,1)}
  for(const k in n){const c=n[k];if(Array.isArray(c))c.forEach(x=>x&&x.type&&walk(x,n));else if(c&&c.type)walk(c,n)}};
walk(parse(s,{ecmaVersion:2022}),{});E.sort((x,y)=>y[0]-x[0]);
for(const[i,j,t]of E){const pre=/[A-Za-z0-9_$]/.test(s[i-1]||'')?' ':'';s=s.slice(0,i)+pre+t+s.slice(j)}
const H={};for(const l of fs.readFileSync('html.txt','utf8').split('\n'))if(l){const[d,e]=l.split('¦');H[d]=e}
s=s.replace('{}/*HTMLTEXTE*/',()=>JSON.stringify(H));
const rest=[...h.slice(h.indexOf('<body'),h.indexOf('<script>')).matchAll(/>([^<>]+)</g)].map(m=>m[1].trim()).filter(x=>/[A-Za-zÄÖÜ]{2}/.test(x)&&!(x in H));
process.stderr.write(E.length+' Texte ersetzt; nicht übersetzt: '+JSON.stringify([...offen.keys()])+'\nHTML offen: '+JSON.stringify([...new Set(rest)])+'\nunbenutzt: '+JSON.stringify([...T.keys()].filter(k=>!da.has(k)))+'\n');
process.stdout.write(h.slice(0,a)+s+h.slice(b));
