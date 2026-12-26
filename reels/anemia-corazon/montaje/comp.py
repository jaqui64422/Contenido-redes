import sys,os,subprocess,cv2,numpy as np,glob
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import SEG,START
V={i:f'../w/c{i}.mp4' for i in range(1,7)}
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
Z=[[(0,1,1.03),(3.3,1.05,1.07)],[(0,1,1.03)],[(0,1.05,1.07)],[(0,1.0,1.02),(2.35,1.06,1.08)],[(0,1,1.03),(4.6,1.06,1.08)],[(0,1.0,1.02),(4.05,1.06,1.08)],[(0,1,1.03),(7.0,1.06,1.07),(9.0,1.0,1.02)],[(0,1.04,1.06),(3.65,1.0,1.03)]]
def src(f):
    for i,((c,a,b),s) in enumerate(zip(SEG,START)):
        if f<s+b-a: return i,min(a+f-s,222 if c==5 else 9999)
    return i,222
def zoom(i,g):
    t=(g-SEG[i][1])/30;L=Z[i]
    k=max(j for j,q in enumerate(L) if t>=q[0]-1e-6);e=L[k+1][0] if k+1<len(L) else (SEG[i][2]-SEG[i][1])/30
    return L[k][1]+(L[k][2]-L[k][1])*(t-L[k][0])/(e-L[k][0])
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
    return cv2.warpAffine(x,np.float32([[z,0,0],[0,z,0]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.515),0,255)
LUT=np.dstack([np.clip(lut*k,0,255) for k in(1.0,1.0,.99)]).astype(np.uint8)
BN=88;_b=[]
def broll(f):
    # video de las escaleras a 1.4x, con acercamiento suave
    if not _b:
        q=cv2.VideoCapture('../w/b.mp4')
        while 1:
            ok,x=q.read()
            if not ok:break
            _b.append(x)
    x=_b[min(len(_b)-1,round(f/30*1.4*24))];z=1.5*(1+.05*f/BN)
    x=cv2.warpAffine(x,np.float32([[z,0,540-360*z],[0,z,700-466.7*z]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(255*(np.arange(256)/255)**.84,0,255).astype(np.uint8)[x]
def frame(f,fr,d):
    if f<BN: return over(broll(f),f'{d}/F{f:05d}.png')
    z=zoom(*src(f))+(.0006*(f-1565) if f>1565 else 0)
    base=tf(fr,z);b=cv2.GaussianBlur(base,(0,0),1.6);base=cv2.addWeighted(base,1.15,b,-.15,0)
    base=cv2.LUT(base,LUT)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=np.clip(tf(mask(fr),z),0,1)[...,None]
        base=(over(base.copy(),bp)*(1-m)+base*m).astype(np.uint8)
    return over(base,f'{d}/F{f:05d}.png')
if __name__=='__main__':
    d=sys.argv[1];caps={}
    def get(f):
        i,g=src(f);c=caps.setdefault(i,[cv2.VideoCapture(V[SEG[i][0]]),-9,None])
        if g!=c[1]:
            if g!=c[1]+1:c[0].set(cv2.CAP_PROP_POS_FRAMES,g)
            ok,im=c[0].read();assert ok,(i,g);c[1]=g;c[2]=im
        return c[2]
    if sys.argv[2]=='still':
        ims=[]
        for t in sys.argv[3:]:
            f=round(float(t)*30);ims.append(cv2.resize(frame(f,get(f),d),(432,768),interpolation=cv2.INTER_AREA))
        n=4;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for f in range(a,b):ff.stdin.write(frame(f,get(f),d).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
