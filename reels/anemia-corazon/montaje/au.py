import numpy as np,subprocess,wave
from plan import SEG,START,DUR
R=48000;N=int(DUR*R)
def L(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
v=np.zeros(N+R,np.float32)
for (c,a,b),st in zip(SEG,START):
    s=L(f'../w/n{c}.wav')[a*1600:b*1600];n=int(.03*R);k=60 if c in(1,2) else n
    s[:k]*=np.linspace(0,1,k);s[-n:]*=np.linspace(1,0,n);v[st*1600:st*1600+len(s)]+=s
fx=np.zeros_like(v);lib={}
def P(n,at,db,cut=None,peak=False,new=0):
    if at>=6 and not new: at+=410/30
    if n not in lib:
        x=L(f'../sfx/{n}.wav');x/=abs(x).max();lib[n]=x[max(0,np.argmax(abs(x)>.06)-240):]
    x=lib[n].copy()
    if cut: x=x[:int(cut*R)];k=min(len(x),int(.15*R));x[-k:]*=np.linspace(1,0,k)
    if peak: at-=np.argmax(np.convolve(abs(x),np.ones(960)/960,'same'))/R
    i=max(0,int(at*R));x=x[:len(fx)-i];fx[i:i+len(x)]+=x*10**(db/20)
P('tecl',.03,-13,1.4);P('pop1',.52,-14);P('lat',1.3,-13,1.5)
P('wh2',2.95,-15,peak=True);P('wh1',3.4,-14,peak=True);P('wh2',4.85,-14,peak=True);P('gota',5.0,-15)
P('pop1',6.07,-15)
P('pop1',6.8,-15,new=1);P('wh2',7.6,-17,peak=True,new=1);P('pop1',10.9,-15,new=1);P('pop2',11.45,-13,new=1);P('pop2',11.8,-13,new=1);P('pop1',12.95,-15,new=1)
P('pop1',14.65,-15,new=1);P('wh1',15.3,-15,peak=True,new=1);P('wh2',15.9,-17,peak=True,new=1);P('wh1',17.05,-14,peak=True,new=1);P('wh2',17.5,-14,peak=True,new=1);P('lat',17.7,-13,1.6,new=1)
for a in(7.47,8.72,9.52):P('lapiz',a,-14)
P('wh1',10.9,-14,peak=True);P('wh2',11.7,-14,peak=True);P('ding',11.85,-19)
P('pop1',12.77,-15);P('pop1',14.67,-15)
for i in range(4):P('pop2',15.05+.24*i,-20+i)
P('pop1',16.67,-15);P('wh1',19.6,-14,peak=True);P('thud',19.75,-14)
P('pop1',20.77,-15);P('pop2',22.82,-15);P('lapiz',23.72,-12);P('pop2',24.37,-15);P('lapiz',24.97,-12)
P('wh1',27.7,-14,peak=True);P('wh2',28.6,-14,peak=True);P('thud',28.75,-14)
P('pop1',29.52,-15);P('pop1',31.77,-15);P('pop2',32.82,-14);P('tecl',34.1,-17,.65)
P('ding',35.32,-17);P('click',36.6,-15);P('pop1',38.74,-13);P('lat',38.95,-15,1.0)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v[:N]);wr('fx.wav',fx[:N])
