import sys,os,subprocess,cv2,numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import SEG,NF,o
V='base.mp4'
HOLD=1491  # último cuadro con sonrisa y ojos abiertos
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
# (desde, zoom inicial, zoom final): cambia en los puntos de frase
Z=[(0,1.0,1.05),(o('c46',2/30),1.08,1.10),(o('c46',2.76),1.0,1.03),(o('c46',6.2),1.10,1.13),(o('c46',8.45),1.0,1.02),(o('87a',2/30),1.08,1.10),(o('87a',2.2),1.0,1.02),(o('87a',4.3),1.04,1.06),(o('87a',9.1),1.0,1.04),(o('330',1/30),1.08,1.10),(o('330',3.05),1.0,1.05),(o('330',9.45),1.0,1.03),(o('129',1/30),1.08,1.11),(o('129',4.0),1.0,1.06),(99,1,1)]
def zoom(t):
    t=min(t,HOLD/30)
    for (a,p,q),(b,_,_) in zip(Z,Z[1:]):
        if a-1e-3<=t<b-1e-3: return p+(q-p)*(t-a)/(min(b,HOLD/30+.001)-a)
    return 1
def over(im,png):
    o_=cv2.imread(png,-1);x,y,w,h=cv2.boundingRect(o_[...,3])
    if w:
        s=o_[y:y+h,x:x+w].astype(np.float32);a=s[...,3:]/255
        im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+s[...,:3]*a).astype(np.uint8)
    return im
def mask(fr):
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)))
    a=(1-np.squeeze(r.confidence_masks[0].numpy_view())).astype(np.float32)
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    return np.clip((cv2.ximgproc.guidedFilter(g,a,15,1e-4)-.12)/.76,0,1)
def tf(x,z):
    return cv2.warpAffine(x,np.float32([[z,0,450*(1-z)],[0,z,1000*(1-z)]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.515),0,255)
LUT=np.dstack([np.clip(lut*k,0,255) for k in(.975,1.0,1.02)]).astype(np.uint8)
def frame(f,fr,d):
    z=zoom(f/30);base=tf(fr,z);b=cv2.GaussianBlur(base,(0,0),1.6);base=cv2.LUT(cv2.addWeighted(base,1.3,b,-.3,0),LUT)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=np.clip(tf(mask(fr),z),0,1)[...,None];base=(over(base.copy(),bp)*(1-m)+base*m).astype(np.uint8)
    return over(base,f'{d}/F{f:05d}.png')
if __name__=='__main__':
    d=sys.argv[1];cap=cv2.VideoCapture(V)
    if sys.argv[2]=='still':
        ims=[]
        for t in sys.argv[3:]:
            f=round(float(t)*30);cap.set(cv2.CAP_PROP_POS_FRAMES,min(f,HOLD));ims.append(cv2.resize(frame(f,cap.read()[1],d),(432,768),interpolation=cv2.INTER_AREA))
        n=5;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','17','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        cap.set(cv2.CAP_PROP_POS_FRAMES,min(a,HOLD));fr=None
        for f in range(a,b):
            if f<=HOLD:
                ok,x=cap.read()
                if ok:fr=x
            ff.stdin.write(frame(f,fr,d).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
