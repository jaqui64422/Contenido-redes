import cv2,subprocess,numpy as np
from comp import mask,tf,over,LUT
css="@font-face{font-family:P;font-weight:800;src:url(Poppins-ExtraBold.ttf)}@font-face{font-family:C;font-weight:300 700;src:url(corm.ttf)}*{margin:0}body{width:1080px;height:1920px;position:relative;font-family:P;font-weight:800;text-align:center;letter-spacing:-4px}div{position:absolute;left:0;right:0;line-height:1}.d{color:#3E1640;-webkit-text-stroke:12px #fff;paint-order:stroke fill;filter:drop-shadow(0 12px 22px rgba(62,22,64,.45))}.w{color:#fff;text-shadow:0 8px 0 #6A2A68,0 16px 40px rgba(62,22,64,.55)}"
open('pb.html','w').write(f'<meta charset=utf-8><style>{css}</style><div class=d style="top:360px;font-size:134px">¿Triglicéridos</div><div class=w style="top:505px;font-size:236px">ALTOS?</div>')
open('pf.html','w').write(f'<meta charset=utf-8><style>{css}</style><div style="top:1385px;left:590px;right:40px"><span style="display:inline-block;background:linear-gradient(90deg,#6A2A68,#3E1640);color:#fff;font-size:62px;letter-spacing:-1px;line-height:1.15;padding:22px 44px;border-radius:44px;border:5px solid #fff;box-shadow:0 18px 50px rgba(62,22,64,.5)">No es solo<br><span style="color:#F5B79F">la grasa</span></span></div>')
open('p.js','w').write("const{chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});for(const n of['pb','pf']){await p.goto('file://'+process.cwd()+'/'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:n+'.png',omitBackground:true})}await b.close()})()")
subprocess.run(['node','p.js'],check=True)
c=cv2.VideoCapture('base.mp4');S=[]
for t in(3.4,):
    c.set(cv2.CAP_PROP_POS_FRAMES,round(t*30));fr=c.read()[1];b=cv2.LUT(tf(fr,1.0),LUT);m=mask(fr)[...,None]
    x=over((over(b.copy(),'pb.png')*(1-m)+b*m).astype(np.uint8),'pf.png');cv2.imwrite(f'port_{t}.png',x);S.append(cv2.resize(x,(480,853),interpolation=cv2.INTER_AREA))
cv2.imwrite('ports.jpg',np.hstack(S))
