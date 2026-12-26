import sys,os,subprocess,cv2,numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import SEG,START,ZO,N
cv2.setNumThreads(1)
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
def zoom(f):
    i=max(k for k,s in enumerate(START) if s<=f);_,a,b=SEG[i];p=min(1,(f-START[i])/(b-a));return ZO[i][0]+(ZO[i][1]-ZO[i][0])*p
def over(im,png):
    o=cv2.imread(png,-1);x,y,w,h=cv2.boundingRect(o[...,3])
    if w:
        s=o[y:y+h,x:x+w].astype(np.float32);a=s[...,3:]/255
        im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+s[...,:3]*a).astype(np.uint8)
    return im
def mask(fr):
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)))
    a=(1-np.squeeze(r.confidence_masks[0].numpy_view())).astype(np.float32);a=cv2.resize(a,(1080,1920))
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    return np.clip((cv2.ximgproc.guidedFilter(g,a,12,1e-4)-.15)/.7,0,1)
def tf(x,z):
    return cv2.warpAffine(x,np.float32([[z,0,480*(1-z)],[0,z,1000*(1-z)]]),(1080,1920),flags=cv2.INTER_CUBIC)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.51),0,255).astype(np.uint8)
def frame(f,fr,d):
    z=zoom(f);b=tf(fr,z);b=cv2.addWeighted(b,1.25,cv2.GaussianBlur(b,(0,0),1.6),-.25,0);b=cv2.LUT(b,lut)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=np.clip(tf(mask(fr),z),0,1)[...,None];b=(over(b.copy(),bp)*(1-m)+b*m).astype(np.uint8)
    return over(b,f'{d}/F{f:05d}.png')
d=sys.argv[1];cap=cv2.VideoCapture('base.mp4')
if sys.argv[2]=='still':
    ims=[]
    for t in sys.argv[3:]:
        f=round(float(t)*30);cap.set(cv2.CAP_PROP_POS_FRAMES,f);ims.append(cv2.resize(frame(f,cap.read()[1],d),(405,720),interpolation=cv2.INTER_AREA))
    n=6;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
else:
    a,b=int(sys.argv[2]),int(sys.argv[3]);cap.set(cv2.CAP_PROP_POS_FRAMES,a)
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','16','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
    for f in range(a,b):ff.stdin.write(frame(f,cap.read()[1],d).tobytes())
    ff.stdin.close();sys.exit(ff.wait())
