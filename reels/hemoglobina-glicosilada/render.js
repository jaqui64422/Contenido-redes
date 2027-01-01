// node render.js words.json outdir [parte total | --at t1,t2]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,wf,out,a,b]=process.argv;
let W=JSON.parse(fs.readFileSync(wf)),T=[];
for(const w of W){if(/^\.\d/.test(w[0])){const p=T[T.length-1];p[0]+=w[0];p[2]=w[2]}else T.push([...w])}
let i=0;const pages=fs.readFileSync(path.join(__dirname,'subtitulos.txt'),'utf8').trim().split('|').map(p=>{let k=false;const w=[];
 for(let tok of p.trim().split(/\s+/)){if(tok[0]=='*'){k=true;tok=tok.slice(1)}const end=tok.endsWith('*');if(end)tok=tok.slice(0,-1);
  for(const x of tok.split('_')){if(x=='ciencia.'){w.push({x,a:w[w.length-1].a+.25,b:w[w.length-1].b,k})}else{const q=T[i++];if(!q)throw 'faltan palabras en '+p;
   const n=s=>s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');if(n(q[0])!=n(x))console.error('≠',q[0],'→',x);w.push({x,a:q[1],b:q[2],k})}}if(end)k=false}
 return{w,a:w[0].a,b:w[w.length-1].b}});pages[0].a=0;if(i!=T.length)throw 'sobran palabras '+i+'/'+T.length;
(async()=>{const br=await chromium.launch(),pg=await br.newPage({viewport:{width:1080,height:3840}});
 await pg.goto('file://'+path.join(__dirname,'overlay.html'));
 await pg.evaluate(()=>window.ready);await pg.evaluate(p=>caps(p),pages);
 await pg.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())));
 const N=1686,cdp=await pg.context().newCDPSession(pg);await cdp.send('Emulation.setDefaultBackgroundColorOverride',{color:{r:0,g:0,b:0,a:0}});
 let L=a=='--at'?b.split(',').map(x=>Math.round(x*30)):[...Array(N).keys()].filter(n=>n>=Math.floor(N*a/b)&&n<Math.floor(N*(+a+1)/b));
 for(const n of L){await pg.evaluate(t=>R(t),n/30);const r=await cdp.send('Page.captureScreenshot',{format:'png',optimizeForSpeed:true});
  fs.writeFileSync(`${out}/${String(n).padStart(5,'0')}.png`,Buffer.from(r.data,'base64'))}
 await br.close()})().catch(e=>{console.error(e);process.exit(1)});
