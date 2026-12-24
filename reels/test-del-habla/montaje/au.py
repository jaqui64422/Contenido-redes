import numpy as np,subprocess,wave
from plan import END,FREEZE,B
R=48000
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../audio2.wav','-af','highpass=f=85,afftdn=nr=12:nf=-32','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
N=int(END*R);v=np.pad(v,(0,max(0,N-len(v))))[:N]
rng=np.random.default_rng(1);fx=np.zeros(N+R,np.float32)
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
for a in(2.66,3.2,6.75,7.6,16.9,17.85,29.08,29.55,39.55,40.28):put(whoosh(),a-.05,.45)
for a in(4.85,5.8,8.32,10.62,12.66,19.12,24.06,31.62,32.1,33.4,34.24,40.85,41.65,42.45,44.62):put(pop(),a,.10)
put(bell(784),15.12,.07);put(bell(1047),15.22,.05)
put(bell(880),21.45,.05);put(bell(659),26.85,.05);put(bell(784),36.12,.05)
for i_,f_ in enumerate((587,784,1175)):put(bell(f_),46.55+.13*i_,.06)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v);wr('fx.wav',fx[:N])
