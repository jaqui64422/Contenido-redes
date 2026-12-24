const{chromium}=require('playwright');const fs=require('fs');
const BW=[[2.66,4.4],[6.75,8.3],[16.9,19.1],[29.08,31.55],[39.55,42.45]];
(async()=>{const [,,dir,...ts]=process.argv;fs.mkdirSync(dir,{recursive:true});
let fr;if(ts[0]=='all'){const k=+ts[1],n=+ts[2],N=+ts[3];fr=[];for(let i=k;i<N;i+=n)fr.push(i)}else fr=ts.map(t=>Math.round(t*30));
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/ov.html');await p.evaluate(c=>setCaps(c),JSON.parse(fs.readFileSync('caps.json')));await p.evaluate(()=>document.fonts.ready);
for(const f of fr){const t=f/30;for(const L of ['F','B']){if(L=='B'&&!BW.some(([a,z])=>t>=a&&t<=z))continue;
await p.evaluate(([t,L])=>draw(t,L),[t,L]);await p.screenshot({path:`${dir}/${L}${String(f).padStart(5,'0')}.png`,omitBackground:true})}}
await b.close()})()
