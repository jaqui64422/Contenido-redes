import numpy as np,subprocess,wave
from plan import *
R=48000
def rd(f,af=None):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
v=np.zeros(int(DUR*R)+R,np.float32)
for (c,a,b),t,n in zip(SEG,ST,nf):
    raw=rd(f'c{c}.mov','volume=-3dB,adeclip,highpass=f=80,afftdn=nr=10:nf=-28')
    cl=rd(f'c{c}.mov','volume=-3dB,adeclip,highpass=f=80,arnndn=m=bd.rnnn:mix=0.92')
    m=min(len(raw),len(cl));w=np.ones(m,np.float32)
    if c==1:w=np.interp(np.arange(m)/R,[0,2.15,2.3],[0,0,1]).astype(np.float32)  # el suspiro queda natural
    x=raw[:m]*(1-w)+cl[:m]*w
    L=round(n*R/30);s=x[int(a*R):int(a*R)+L];k=int(.02*R);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k)
    p=round(t*R);v[p:p+len(s)]+=s
fx=np.zeros_like(v);S={k:rd(f'sfx/{k}.wav') for k in 'chime ding pop pop2 sparkle typing whoosh'.split()}
for k in S:S[k]/=np.abs(S[k]).max()
def put(k,at,g):s=S[k];i=int(at*R);s=s[:len(fx)-i];fx[i:i+len(s)]+=s*g
ty=S['typing'][:int(1.9*R)].copy();ty[-4800:]*=np.linspace(1,0,4800);S['typing']=ty
put('typing',.05,.10)
for a in(4.12,4.37,8.62,21.77,22.37,34.17,34.57,36.05):put('whoosh',a,.20)
for a in(7.2,8.8,13.4,17.6,23.78,24.6,25.4,27.35,36.4,38.55):put('pop',a,.16)
for i in range(12):put('pop2',13.65+1.75*(i+1)/12,.07)
for a in(12.1,15.4,28.85,31.35,32.95):put('ding',a,.11)
put('sparkle',19.0,.07);put('chime',38.7,.10)
q=np.arange(int(.22*R))/R
for t0 in(4.6,34.95):
    for d,g in((0,.30),(.24,.2)):
        i=int((t0+d)*R);fx[i:i+len(q)]+=np.sin(2*np.pi*(62*q-40*q*q))*np.exp(-q*18)*g*np.minimum(1,q*200)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v[:int(DUR*R)]);wr('fx.wav',fx[:int(DUR*R)])
