// node render.js frames <dir>          -> todos los cuadros (4 procesos en paralelo)
// node render.js still <t,t,...> <dir> -> cuadros sueltos PNG
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const FPS=30;
(async()=>{const[m,a,b]=process.argv.slice(2),dir=m=='still'?b:a;fs.mkdirSync(dir,{recursive:true});
 const job=async(ts,ext,name)=>{const br=await chromium.launch({args:['--allow-file-access-from-files']}),p=await br.newPage({viewport:{width:1080,height:1920}});p.on('console',x=>console.log(x.text()));p.on('pageerror',e=>{console.error(e);process.exit(1)});
  await p.goto('file://'+path.join(__dirname,'reel.html')+'#r');await p.evaluate(()=>ready);
  for(const t of ts){const d=await p.evaluate(([t,e])=>{draw(t);return document.getElementById('c').toDataURL('image/'+e,.95)},[t[1],ext]);fs.writeFileSync(path.join(dir,name(t[0])),Buffer.from(d.split(',')[1],'base64'))}
  await br.close()};
 if(m=='still')return job(a.split(',').map((t,i)=>[i,+t]),'png',i=>`s${String(i).padStart(2,'0')}.png`);
 const all=[...Array(Math.round(40.5*FPS)).keys()].map(i=>[i,i/FPS]).filter(x=>x[1]>=+(process.env.DESDE||0));
 await Promise.all([0,1,2,3].map(k=>job(all.filter((_,i)=>i%4==k),'jpeg',i=>`f${String(i).padStart(5,'0')}.jpg`)));
})();
