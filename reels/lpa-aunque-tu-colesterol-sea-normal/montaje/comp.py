import sys,os,subprocess,cv2,numpy as np,glob
import mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
from plan import SEG,FREEZE,DUR
W=lambda k:f'../w/c{k}.mp4'
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="seg.tflite"),output_confidence_masks=True))
def src(f):
    t=f/30;acc=0
    for i,(k,a,b,z0,z1) in enumerate(SEG):
        if t<acc+b-a-1e-6: return k,a+t-acc,z0+(z1-z0)*(t-acc)/(b-a)
        acc+=b-a
    k,a,b,z0,z1=SEG[-1];return k,b-1/30,z1+.05*(t-acc)/FREEZE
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
    s=z;M=np.float32([[s,0,480-480*s],[0,s,1000-1000*s]])
    return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.515),0,255)
LUT=np.dstack([np.clip(lut*k,0,255) for k in(.975,1.0,1.02)]).astype(np.uint8)
def frame(f,fr,d):
    _,_,z=src(f)
    base=tf(fr,z);b=cv2.GaussianBlur(base,(0,0),1.6);base=cv2.addWeighted(base,1.3,b,-.3,0)
    base=cv2.LUT(base,LUT)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=np.clip(tf(mask(fr),z),0,1)[...,None]
        base=(over(base.copy(),bp)*(1-m)+base*m).astype(np.uint8)
    return over(base,f'{d}/F{f:05d}.png')
def rd(f,st={}):
    k,s,_=src(f);s=round(s*30)
    if st.get('k')!=k: st.update(k=k,c=cv2.VideoCapture(W(k)),p=-1)
    if s<st['p']: st.update(c=cv2.VideoCapture(W(k)),p=-1)
    while st['p']<s:
        ok,x=st['c'].read();st['p']+=1
        if ok: st['x']=x
    return st['x']
if __name__=='__main__':
    d=sys.argv[1];
    if sys.argv[2]=='still':
        ims=[]
        for t in sys.argv[3:]:
            f=round(float(t)*30);ims.append(cv2.resize(frame(f,rd(f),d),(288,512),interpolation=cv2.INTER_AREA))
        n=7;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for f in range(a,b):
            fr=rd(f)
            ff.stdin.write(frame(f,fr,d).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
