# Audio original: monitor + latido + caja de música con "Noche de paz" (melodía de 1818, dominio público)
import numpy as np, wave, sys
SR=48000;D=16;o=np.zeros((SR*D,2));rng=np.random.default_rng(1)
def add(t,x,g=1,pan=0):
    i=int(t*SR);x=x[:len(o)-i];o[i:i+len(x),0]+=x*g*(1-max(0,pan));o[i:i+len(x),1]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
f=lambda m:440*2**((m-69)/12)
def box(m,d=2.6):
    t=T(d);return sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-t*k) for r,a,k in[(1,1,2.2),(2,.35,3.5),(3,.12,6),(5.4,.1,14)])*np.minimum(1,t/.003)
def pad(ns,d):
    t=T(d+.8);e=np.minimum(1,t/.5)*np.minimum(1,np.maximum(0,(d+.8-t)/.8))
    return sum(np.sin(2*np.pi*f(n)*t*(1+dt))for n in ns for dt in(-.0015,.0015))*e
def beep():
    t=T(.13);return np.sin(2*np.pi*f(81)*t)*np.minimum(1,np.minimum(t/.008,(.13-t)/.03))
def thump(fr=62):
    t=T(.3);return np.sin(2*np.pi*(fr*t+2.2*(1-np.exp(-t*30))))*np.exp(-t*15)
for x in(180,540,900):
    t=(x-70)/1060*2.65;add(t,beep(),.13);add(t,thump(),.5);add(t+.2,thump(75),.28)
add(2.62,thump(),.6);add(2.84,thump(75),.4)
for i,m in enumerate([60,64,67,72,76,79,84,88]):add(3.05+i*.11,box(m,1.5),.06+.008*i,(i-4)/8)
B=60/132;S=4.0
mel=[(0,67),(1.5,69),(2,67),(3,64),(6,67),(7.5,69),(8,67),(9,64),(12,74),(14,74),(15,71),(18,72),(20,72),(21,67),(24,72)]
for b,m in mel:add(S+b*B,box(m+12),.2);add(S+b*B,box(m),.09)
I=(48,55,64);V=(43,50,59)
for b in range(8):
    ch=V if b in(4,5)else I;add(S+b*3*B,pad([n+12 for n in ch],3*B),.022)
    for j,n in enumerate((ch[0],ch[1]+12,ch[2]+12)):add(S+(b*3+j)*B,box(n,1.8),.09,(-.3,.2,.35)[j])
for n in(48,60,64,67,72,76):add(S+24*B,box(n,1.6),.08)
for _ in range(14):add(S+6*B+rng.random()*.5,box(96+rng.choice([0,4,7,12]),1),.02,rng.uniform(-.7,.7))
w=o.copy() # reverberación sencilla
for d,g in((.061,.3),(.097,.25),(.151,.2),(.223,.15),(.331,.1),(.47,.06)):
    k=int(d*SR);w[k:]+=o[:-k,::-1]*g
e=np.minimum(1,(D-np.arange(len(w))/SR)/.9);w*=e[:,None];w=np.tanh(w/np.abs(w).max()*1.3)*.8
with wave.open(sys.argv[1],'wb')as h:h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((w*32767).astype('<i2').tobytes())
