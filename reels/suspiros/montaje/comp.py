import sys,os,subprocess,cv2,numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import nf,Z,N
V='base.mov';NB=sum(nf)
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
def src(f):
    f=min(f,NB-1);a=0
    for i,n in enumerate(nf):
        if f<a+n:return i,f,(f-a)/n
        a+=n
def over(im,png):
    o=cv2.imread(png,-1)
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
    M=np.float32([[z,0,1080-1080*z],[0,z,0]])
    return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.515),0,255)
LUT=np.dstack([np.clip(lut*k,0,255) for k in(.975,1.0,1.02)]).astype(np.uint8)
BR=(262,357);_b={}
def broll(f):
    # video de apoyo: 24 fps a 0,8x, un fotograma por cada fotograma del reel
    if not _b:
        q=cv2.VideoCapture('broll.mov');i=0
        while True:
            ok,x=q.read()
            if not ok:break
            _b[i]=x;i+=1
    n=f-BR[0];x=_b[min(n,len(_b)-1)];z=1+.05*n/95;M=np.float32([[z,0,540-540*z],[0,z,700-700*z]])
    return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_CUBIC)
def frame(f,fr,d):
    i,_,p=src(f);z=Z[i][0]+(Z[i][1]-Z[i][0])*p
    base=tf(fr,z);b=cv2.GaussianBlur(base,(0,0),1.6);base=cv2.addWeighted(base,(1.55 if i in(2,4,5) else 1.25),b,(-.55 if i in(2,4,5) else -.25),0)
    base=cv2.LUT(base,LUT)
    if BR[0]<=f<BR[1]:
        k=min(1,(f-BR[0]+1)/5);base=cv2.addWeighted(broll(f),k,base,1-k,0)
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
            f=round(float(t)*30);cap.set(cv2.CAP_PROP_POS_FRAMES,src(f)[1]);ims.append(cv2.resize(frame(f,cap.read()[1],d),(432,768),interpolation=cv2.INTER_AREA))
        n=5;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        pos=-9;fr=None
        for f in range(a,b):
            s=src(f)[1]
            if s!=pos:
                if s!=pos+1:cap.set(cv2.CAP_PROP_POS_FRAMES,s)
                fr=cap.read()[1];pos=s
            ff.stdin.write(frame(f,fr,d).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
