import sys,os,subprocess,cv2,numpy as np,glob
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import SEG,FREEZE,DUR
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
Z=[s[3:] for s in SEG]
def src(f):
    t=f/30;acc=0
    for i,(c,a,b,*_) in enumerate(SEG):
        if t<acc+b-a-1e-6: return i,a+t-acc,(t-acc)/(b-a)
        acc+=b-a
    return len(SEG)-1,SEG[-1][2]-2/30,1
def over(im,png):
    o=cv2.imread(png,-1)
    x,y,w,h=cv2.boundingRect(o[...,3])
    if w:
        s=o[y:y+h,x:x+w].astype(np.float32);a=s[...,3:]/255
        im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+s[...,:3]*a).astype(np.uint8)
    return im
def mask(fr):
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)))
    a=np.squeeze(r.confidence_masks[0].numpy_view()).astype(np.float32)
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    return np.clip((cv2.ximgproc.guidedFilter(g,a,14,1e-4)-.12)/.76,0,1)
def tf(x,z):
    s=1.10*z;M=np.float32([[s,0,490+(-23-490)*z],[0,s,1000-1000*z]])
    return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
G=np.clip((np.arange(1920)-1540)/230,0,1);G=(G*G*(3-2*G))[:,None,None].astype(np.float32)
PL=np.array([64,22,62],np.float32)
def frame(f,fr,d):
    i,_,p=src(f);z=Z[i][0]+(Z[i][1]-Z[i][0])*p
    base=tf(fr,z);k=.15 if SEG[i][0] in(1,6) else .45;b=cv2.GaussianBlur(base,(0,0),1.8);base=cv2.addWeighted(base,1+k,b,-k,0)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=np.clip(tf(mask(fr),z),0,1)[...,None]
        base=(over(base.copy(),bp)*(1-m)+base*m).astype(np.uint8)
    base=(base*(1-G)+PL*G).astype(np.uint8)
    return over(base,f'{d}/F{f:05d}.png')
if __name__=='__main__':
    d=sys.argv[1];caps={}
    def grab(i,s,st={}):
        c=caps.setdefault(i,cv2.VideoCapture(f's{SEG[i][0]}.mp4'))
        if st.get(i)!=s-1:c.set(cv2.CAP_PROP_POS_FRAMES,s)
        ok,fr=c.read();st[i]=s;assert ok,(i,s);return fr
    if sys.argv[2]=='still':
        ims=[]
        for t in sys.argv[3:]:
            f=round(float(t)*30);i,s,_=src(f);ims.append(cv2.resize(frame(f,grab(i,round(s*30)),d),(432,768),interpolation=cv2.INTER_AREA))
        n=5;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        pos=-9;fr=None
        for f in range(a,b):
            i,s,_=src(f);s=round(s*30)
            if (i,s)!=pos:fr=grab(i,s);pos=(i,s)
            ff.stdin.write(frame(f,fr,d).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
