import sys,os,subprocess,cv2,numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import A_END,FREEZE,B
V='../base.mov'
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
CUTS=[0,2.66,4.42,6.34,8.32,10.64,12.68,15.14,16.4,19.14,21.48,24.08,26.88,28.4,B(0),B(1.04),B(2.72),B(5.48),B(9.14),B(10.56),B(12.06),B(14.22),FREEZE]
def zoom(t):
    k=max(i for i,c in enumerate(CUTS) if c<=t+1e-6)
    z=(1.0 if k%2==0 else 1.1)+.02*(t-CUTS[k])
    return min(z,1.2)
def over(im,png):
    o=cv2.imread(png,-1)
    if o is None: return im
    x,y,w,h=cv2.boundingRect(o[...,3])
    if w:
        s=o[y:y+h,x:x+w].astype(np.float32);a=s[...,3:]/255
        im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+s[...,:3]*a).astype(np.uint8)
    return im
def mask(fr):
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)))
    a=(1-np.squeeze(r.confidence_masks[0].numpy_view())).astype(np.float32)
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    return np.clip((cv2.ximgproc.guidedFilter(g,a,10,1e-4)-.12)/.76,0,1)
def tf(x,z):
    M=np.float32([[z,0,540-540*z],[0,z,760-760*z]])
    return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.515),0,255)
LUT=np.dstack([np.clip(lut*k,0,255) for k in(.975,1.0,1.02)]).astype(np.uint8)
def frame(f,fr,d):
    t=f/30;z=zoom(t)
    base=tf(fr,z);b=cv2.GaussianBlur(base,(0,0),1.6);base=cv2.addWeighted(base,1.3,b,-.3,0)
    base=cv2.LUT(base,LUT)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=np.clip(tf(mask(fr),z),0,1)[...,None]
        base=(over(base.copy(),bp)*(1-m)+base*m).astype(np.uint8)
    return over(base,f'{d}/F{f:05d}.png')
if __name__=='__main__':
    d=sys.argv[1];cap=cv2.VideoCapture(V)
    if sys.argv[2]=='still':
        ims=[]
        for t in sys.argv[3:]:
            f=round(float(t)*30);cap.set(cv2.CAP_PROP_POS_FRAMES,f);ims.append(cv2.resize(frame(f,cap.read()[1],d),(360,640),interpolation=cv2.INTER_AREA))
        n=6;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
        f=0
        while True:
            ok,fr=cap.read()
            if not ok: break
            ff.stdin.write(frame(f,fr,d).tobytes());f+=1
        ff.stdin.close();print('frames',f);sys.exit(ff.wait())
