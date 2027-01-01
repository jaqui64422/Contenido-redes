# python3 componer.py in.mp4 matte.mkv ovl_dir salida ini fin   (o --at t1,t2)
import cv2,numpy as np,sys,subprocess as sp,os
src,mat,ov,out,*r=sys.argv[1:];cv2.setNumThreads(1)
CUTS=[0,1.95,5.0,8.0,12.1,13.84,16.2,18.45,20.0,23.75,27.15,30.3,34.15,36.5,37.7,40.0,43.0,46.25,49.5,50.9,53.3]
def zoom(t):
    i=max(k for k,c in enumerate(CUTS) if c<=t+1e-6);z=lambda k:1.0 if k%2==0 else 1.07
    e=min(1,(t-CUTS[i])/.22);e=1-(1-e)**3
    return (z(i) if i==0 else z(i-1)+(z(i)-z(i-1))*e)+.004*(t-CUTS[i])
cv=cv2.VideoCapture(src);cm=cv2.VideoCapture(mat);n=0;last=None
# leve luz al rostro solo sobre la persona (curva suave)
lut=(255*np.linspace(0,1,256)**.86).astype(np.uint8)
def frame(n,f,m,o):
    z=zoom(n/30)*1.5;M=np.float32([[z,0,540-z*340],[0,z,1120-z*747]])
    M[0,2]=min(0,max(M[0,2],1080-720*z))
    f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.warpAffine(m,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    bl=cv2.GaussianBlur(f,(0,0),1.6);f=cv2.addWeighted(f,1.35,bl,-.35,0)
    a=np.clip((m.astype(np.float32)/255-.06)/.88,0,1)[...,None]
    def over(d,l):
        al=l[...,3:].astype(np.float32)/255;return d*(1-al)+l[...,:3]*al
    x=over(f.astype(np.float32),o[:1920]);x=x*(1-a)+lut[f]*a
    return over(x,o[1920:]).clip(0,255).astype(np.uint8)
at=None
if r[0]=='--at': at=[int(float(x)*30+.5) for x in r[1].split(',')];lo,hi=0,max(at)+1
else: lo,hi=int(r[0]),int(r[1]);p=sp.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -threads 2 -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=sp.PIPE)
while n<hi:
    k,f=cv.read();k2,m=cm.read()
    if k and k2 and n<=1645:last=(f,m[...,0])
    if n>=lo and (at is None or n in at):
        o=cv2.imread(f"{ov}/{n:05d}.png",-1);x=frame(n,*last,o)
        if at: cv2.imwrite(f"{out}/{n:05d}.jpg",cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA))
        else: p.stdin.write(x.tobytes())
    n+=1
if not at:p.stdin.close();sys.exit(p.wait())
