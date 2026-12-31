// Uso: node render.js [t1 t2 ...]  -> con tiempos saca capturas; sin ellos, el MP4 completo
const {chromium}=require('playwright'),{spawn}=require('child_process'),path=require('path');
(async()=>{const out=process.env.OUT||__dirname,ts=process.argv.slice(2).map(Number);
const b=await chromium.launch(),g=await b.newPage({viewport:{width:1080,height:1920}});
g.on('pageerror',e=>console.log('ERR',e.message));
await g.goto('file://'+path.join(__dirname,'planificador.html')+'?render',{waitUntil:'networkidle'});
console.log(await g.evaluate(async()=>{await Promise.all(['100px Allura','40px "DM Serif Display"','600 20px Montserrat'].map(f=>document.fonts.load(f)));await document.fonts.ready;return ['Allura','DM Serif Display','Montserrat'].map(f=>f+':'+[...document.fonts].some(x=>x.family.replace(/"/g,'')===f&&x.status==='loaded')).join(' ')}));
if(ts.length){for(const t of ts){await g.evaluate(t=>render(t),t);await g.screenshot({path:`${out}/f_${String(t).padStart(5,'0')}.png`})}}
else{const F=30,N=25*F,ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',F,'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out+'/mudo.mp4'],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<N;i++){await g.evaluate(t=>render(t),i/F);const s=await g.screenshot({type:'jpeg',quality:96});if(!ff.stdin.write(s))await new Promise(r=>ff.stdin.once('drain',r))}
ff.stdin.end();await new Promise(r=>ff.on('close',r))}
await b.close()})();
