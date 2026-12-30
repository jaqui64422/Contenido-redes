// node render.js            → cuadros + audio + MP4
// node render.js 1.2 4.1    → solo cuadros de prueba
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync:x}=require('child_process');
const FPS=30,DUR=16.2,tmp=process.env.TMP_FRAMES||path.join(require('os').tmpdir(),'feliz-ano');fs.mkdirSync(tmp,{recursive:true});
(async()=>{const br=await chromium.launch(),test=process.argv.slice(2).map(Number),n=test.length||Math.round(FPS*DUR);let i=0;
 await Promise.all([0,1,2,3].map(async()=>{const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e));
  await p.goto('file://'+__dirname+'/animacion.html');await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())));
  while(i<n){const m=i++;await p.evaluate(t=>draw(t),test.length?test[m]:m/FPS);await p.screenshot({path:`${tmp}/${test.length?'t':'f'}${String(m).padStart(4,0)}.jpg`,type:'jpeg',quality:96})}}));
 await br.close();if(test.length)return;
 x('python3',[__dirname+'/audio.py',tmp+'/a.wav']);
 x('ffmpeg',['-nostdin','-y','-loglevel','error','-framerate',FPS,'-i',tmp+'/f%04d.jpg','-i',tmp+'/a.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','slow','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',__dirname+'/feliz-ano-2027.mp4'].map(String));
})();
