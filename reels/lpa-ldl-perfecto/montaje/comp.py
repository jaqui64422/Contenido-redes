import sys,os,subprocess,cv2,numpy as np,glob
from plan import *
def over(im,png):
    o=cv2.imread(png,-1)
    x,y,w,h=cv2.boundingRect(o[...,3])
    if w:
        s=o[y:y+h,x:x+w].astype(np.float32);a=s[...,3:]/255
        im[y:y+h,x:x+w]=(im[y:y+h,x:x+w]*(1-a)+s[...,:3]*a).astype(np.uint8)
    return im
def tf(x,z):
    s=1.5*z;M=np.float32([[s,0,450-300*s],[0,s,1000-1000/1.5*s]])
    return cv2.warpAffine(x,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
lut=np.clip(255*((np.arange(256)/255-.5)*1.05+.515),0,255)
LUT=np.dstack([np.clip(lut*k,0,255) for k in(.975,1.0,1.02)]).astype(np.uint8)
def frame(f,d):
    i=min(f,SRC-1);z=1+.03*max(0,f-SRC+1)/45;fr=cv2.imread(f'c/{i:05d}.png')
    base=tf(fr,z);b=cv2.GaussianBlur(base,(0,0),1.6);base=cv2.addWeighted(base,1.3,b,-.3,0)
    bp=f'{d}/B{f:05d}.png'
    if os.path.exists(bp):
        m=(tf(cv2.imread(f'm/{i:05d}.png',0),z).astype(np.float32)/255)[...,None]
        base=(over(base.copy(),bp)*(1-m)+base*m).astype(np.uint8)
    return over(base,f'{d}/F{f:05d}.png')
if __name__=='__main__':
    d=sys.argv[1]
    if sys.argv[2]=='still':
        ims=[cv2.resize(frame(round(float(t)*30),d),(400,711),interpolation=3) for t in sys.argv[3:]]
        n=5;ims+=[ims[0]*0]*(-len(ims)%n);cv2.imwrite('still.jpg',np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)]))
    else:
        cv2.setNumThreads(1);a,b=int(sys.argv[2]),int(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','fast','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for f in range(a,b):ff.stdin.write(frame(f,d).tobytes())
        ff.stdin.close();sys.exit(ff.wait())
