import numpy as np,subprocess,glob,wave
from plan import SEG,DUR
V=glob.glob('/root/.claude/uploads/*/28f0e60e*.mp4')[0];R=48000
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',V,'-af','highpass=f=85,afftdn=nr=12:nf=-32','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32)
v=np.zeros(int(DUR*R)+R,np.float32);p=0
for a,b in SEG:
    s=x[int(a*R):int(b*R)].copy();n=int(.02*R);n0=n if a else 60
    s[:n0]*=np.linspace(0,1,n0);s[-n:]*=np.linspace(1,0,n);v[p:p+len(s)]=s;p+=int((b-a)*R)
g=np.ones(len(v),np.float32);t=np.arange(len(v))/R
for a,b in((3.8,5.72),(18.75,19.55),(43.5,99)):
    g=np.minimum(g,np.interp(t,[a-.15,a+.1,b-.08,b],[1,.08,.08,1]))
v*=g
rng=np.random.default_rng(1);fx=np.zeros_like(v)
def put(s,at,k): i=int(at*R);fx[i:i+len(s)]+=s*k
def pop(f=520): 
    q=np.arange(int(.13*R))/R;return np.sin(2*np.pi*(f*q+f*2.2*q*q))*np.exp(-q*34)
def tick():
    n=int(.02*R);return rng.normal(0,1,n)*np.exp(-np.arange(n)/R*300)
def whoosh(d=.45):
    n=int(d*R);w=np.convolve(rng.normal(0,1,n),np.ones(24)/24,'same');return w*np.sin(np.pi*np.arange(n)/n)**2
def bell(f):
    q=np.arange(int(.9*R))/R;return sum(np.sin(2*np.pi*f*m*q)*np.exp(-q*(5+3*m))/m for m in(1,2,3))
for i in range(17):put(tick(),.05+i*.108+rng.uniform(-.02,.02),.05)
put(tick(),2.1,.14);put(bell(784),2.2,.06);put(bell(587),3.05,.06)
for a in(3.75,3.97,17.42,18.05):put(whoosh(),a,.5)
for a in(5.95,8.6,10.0,16.1,19.85,22.5,23.75,27.3,31.8,36.45,37.35,38.2,40.0):put(pop(),a,.10)
put(bell(784),13.65,.07);put(bell(1047),13.75,.05);put(bell(880),18.35,.05);put(bell(784),40.05,.05)
for i_,f_ in enumerate((587,784,1175)):put(bell(f_),43.3+.13*i_,.06)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v[:int(DUR*R)]);wr('fx.wav',fx[:int(DUR*R)])
