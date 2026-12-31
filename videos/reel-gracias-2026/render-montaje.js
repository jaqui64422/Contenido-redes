// node render-montaje.js <salida> <t1,t2|''> <carpeta con los fotogramas de la toma>
const {chromium}=require('playwright'),path=require('path');
(async()=>{const out=process.argv[2],src=process.argv[4],ts=process.argv[3]&&process.argv[3].split(',').map(Number),N=30.5*30,W=4;
const br=await chromium.launch();await Promise.all([...Array(ts?1:W).keys()].map(async w=>{const p=await br.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.join(__dirname,'montaje.html'));await p.evaluate(s=>{window.SRC='file://'+s;return Promise.all([...document.fonts].map(f=>f.load())).then(()=>1)},src);await p.waitForTimeout(500);
if(ts)for(const t of ts){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/s_${t}.jpg`,type:'jpeg',quality:85})}
else for(let i=w;i<N;i+=W){await p.evaluate(t=>seek(t),i/30);await p.screenshot({path:`${out}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:95})}}));await br.close()})()
