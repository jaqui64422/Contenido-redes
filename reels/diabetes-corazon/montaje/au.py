import numpy as np,subprocess,wave
from plan import SEG,START,DUR
R=48000;N=int(DUR*R)
def L(p,*f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,*f,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
C={c:L(f'../src/c{c}.mp4','-af','highpass=f=85,afftdn=nr=10:nf=-30') for c in range(1,6)}
for c in C:C[c]*=.12/np.sqrt((C[c]**2).mean())
v=np.zeros(N+R,np.float32)
for (c,a,b),st in zip(SEG,START):
    s=C[c][a*1600:b*1600].copy();n=int(.025*R);k=60 if c==1 else n
    s[:k]*=np.linspace(0,1,k);s[-n:]*=np.linspace(1,0,n);v[st*1600:st*1600+len(s)]+=s
fx=np.zeros(N+4*R,np.float32);S={}
def put(n,at,k,cut=None):
    if n not in S:S[n]=L(n+'.wav')
    s=S[n].copy()
    if cut:s=s[:int(cut*R)];m=int(.15*R);s[-m:]*=np.linspace(1,0,m)
    i=int(max(0,at)*R);fx[i:i+len(s)]+=s*k
put('typing',.02,.22,1.05)
for a in(1.45,1.85,2.8,3.75,21.45,21.95,32.4,33.6):put('whoosh',a-.08,.32)
P=[4.66,8.1,9.75,11.9,12.3,12.65,13.4,16.8,23.15,25.05,27.85,29.4,30.05,30.6,34.7,38.75,39.0,39.25,39.5,39.75,41.05,44.2,44.37,44.54,44.71,44.88,45.6,47.2]
for i,a in enumerate(P):put('pop' if i%2==0 else 'pop2',a,.24)
for i in range(4):put('pop',7.0+.12*i,.2)
for a in(5.0,15.7,36.4,40.1):put('ding',a,.18)
put('whoosh',19.7,.2);put('sparkle',41.2,.14);put('chime',46.5,.28)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v[:N]);wr('fx.wav',fx[:N])
