// node render.js <carpeta_temporal> [segundos,sueltos]  -> cuadros JPG a 30 fps
const{chromium}=require('playwright'),fs=require('fs');(async()=>{const d=process.argv[2],only=process.argv[3];
const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage();p.on('pageerror',e=>console.log(String(e)));
await p.goto('file://'+__dirname+'/animacion.html#r');await p.waitForFunction('window.ready');
const T=only?only.split(',').map(Number):[...Array(480)].map((_,i)=>i/30);
for(let i=0;i<T.length;i++){const u=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.96)},T[i]);
fs.writeFileSync(d+'/'+String(i).padStart(4,'0')+'.jpg',Buffer.from(u.split(',')[1],'base64'))}await b.close()})()
