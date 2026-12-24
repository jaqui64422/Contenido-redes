import numpy as np,subprocess
R=48000
src=open('../ref/reels/pastilla-manana-o-noche/montaje/au.py').read()
from plan import SEG,DUR
X={k:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'../w/c{k}.mp4','-af','highpass=f=85,afftdn=nr=10:nf=-45','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32) for k in range(1,8)}
def rms(k,a,b):
    x=X[k][int(a*R):int(b*R)];n=R//20;e=np.array([np.sqrt(np.mean(x[i:i+n]**2)) for i in range(0,len(x)-n,n)]);return np.sqrt(np.mean(e[e>.012]**2))
v=np.zeros(int(DUR*R)+R,np.float32);acc=0
for k,a,b,*_ in SEG:
    s=X[k][int(a*R):int(b*R)].copy();p=int(acc*R)
    K=[q for q in SEG if q[0]==k];s*=.1/rms(k,K[0][1],K[-1][2])
    n=int(.012*R);s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);v[p:p+len(s)]=s;acc+=b-a
import wave
a=src.index("rng=");b=src.index("for i in range(17)");c=src.index("def wr(")
exec(src[a:b]);exec(src[c:src.index("wr('v.wav'")])
for i in range(16):put(tick(),.03+i*.09+rng.uniform(-.02,.02),.05)
for q in(2.63,2.9,5.85,6.7,24.3,24.7,42.15,42.55):put(whoosh(),q,.5)
for q in(1.15,7.55,8.1,9.6,11.2,14.0,16.55,17.68,26.45,29.6,30.4,31.0,33.4,37.35,39.1,40.25,41.1,43.9,44.2):put(pop(),q,.10)
for i in range(4):put(pop(480+60*i),34.25+i*.5,.10)
put(whoosh(.6),12.6,.4)
for q,f in((1.5,784),(18.45,880),(21.0,784),(23.2,587),(26.5,1047)):put(bell(f),q,.05)
for i,f in enumerate((587,784,1175)):put(bell(f),44.0+.13*i,.05)
wr('v.wav',v[:int(DUR*R)]);wr('fx.wav',fx[:int(DUR*R)])
