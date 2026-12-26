import numpy as np,subprocess,glob,wave
from plan import SEG,DUR,D
R=48000
v=np.zeros(int(DUR*R)+R,np.float32);p=0;X={}
for c,a,b,*_ in SEG:
    if c not in X:X[c]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'c{c}.mp4','-ac','1','-af','areverse,apad=pad_dur=0.5,areverse,highpass=f=85,aresample=48000,arnndn=m=sh.rnnn:mix=0.9,atrim=start=0.5,asetpts=N/SR/TB','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if p==0: # clip 1: limpieza suave; la red neuronal se comía la «M» inicial
        X[c]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','c1.mp4','-ac','1','-af','highpass=f=60,aresample=48000,afftdn=nr=10:nf=-30','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s=X[c][int(a*R):int(b*R)].copy();n=int(.015*R)
    s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);v[p:p+len(s)]=s;p+=int(round((b-a)*R))
rng=np.random.default_rng(1);fx=np.zeros_like(v)
def put(s,at,k,sh=True):
    if sh and at>6.25:at+=D
    i=int(at*R);fx[i:i+len(s)]+=s*k
def pop(f=520): 
    q=np.arange(int(.13*R))/R;return np.sin(2*np.pi*(f*q+f*2.2*q*q))*np.exp(-q*34)
def tick():
    n=int(.02*R);return rng.normal(0,1,n)*np.exp(-np.arange(n)/R*300)
def whoosh(d=.45):
    n=int(d*R);w=np.convolve(rng.normal(0,1,n),np.ones(24)/24,'same');return w*np.sin(np.pi*np.arange(n)/n)**2
def bell(f):
    q=np.arange(int(.9*R))/R;return sum(np.sin(2*np.pi*f*m*q)*np.exp(-q*(5+3*m))/m for m in(1,2,3))
for i in range(11):put(tick(),.3+i*.112+rng.uniform(-.02,.02),.05)
put(bell(587),.8,.05)
for a in(2.05,2.75,11.35,12.0,37.6,38.42):put(whoosh(),a,.22)
for a in(3.7,5.4,5.85,6.4,9.65,13.25,16.7,21.5,26.25,30.4,32.75,33.75,35.0,40.25,41.2,42.65):put(pop(),a,.10)
put(pop(),8.28,.10,False);put(whoosh(.8),8.7,.2,False);put(bell(880),9.8,.05);put(pop(300),25.0,.12);put(bell(784),27.8,.07);put(bell(1047),27.9,.05);put(bell(1047),33.8,.05)
for i_,f_ in enumerate((587,784,1175)):put(bell(f_),46.4+.13*i_,.06)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v[:int(DUR*R)]);wr('fx.wav',fx[:int(DUR*R)])
