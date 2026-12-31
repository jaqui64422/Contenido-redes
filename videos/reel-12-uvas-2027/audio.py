# Música original sintetizada (sin derechos de terceros): 12 campanadas, arpegio, colchón y latido final.
import numpy as np, wave, sys
SR=48000; DUR=40.5; H=3.125; W=2.5; END=H+12*W; B=END+3.1; Q=.625
n=int(SR*DUR); dry=np.zeros((n,2)); wet=np.zeros((n,2)); rng=np.random.default_rng(7)
hz=lambda m:440*2**((m-69)/12)
def put(x,t,g=1,pan=0,send=.3):
    i=int(t*SR); x=x[:max(0,n-i)]
    if not len(x): return
    st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*g
    dry[i:i+len(x)]+=st; wet[i:i+len(x)]+=st*send
T=lambda d:np.arange(int(d*SR))/SR
def bell(m,d=3.5):
    t=T(d);f=hz(m);return sum(a*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k) for r,a,k,p in[(.5,.35,.9,0),(1,1,1.3,1),(2,.55,2,2),(2.4,.22,2.8,0),(3.01,.25,3.6,1),(4.2,.16,5.5,2),(5.4,.08,8,0)])*np.minimum(1,t/.002)
def pluck(m,d=1.4):
    t=T(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+2.4*k))/k**1.5 for k in range(1,6))*np.minimum(1,t/.004)
def pad(ms,d):
    t=T(d);e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6);x=0
    for m in ms:
        for dt in(-.05,.06): x=x+sum(np.sin(2*np.pi*hz(m+dt)*k*t+m*k)/k**2.2 for k in(1,2,3))
    return x*e
def pop():
    t=T(.16);return np.sin(2*np.pi*np.cumsum(280+620*np.exp(-t*30)[::-1])/SR)*np.exp(-t*30)*np.minimum(1,t/.003)
def shim(d=.7):
    t=T(d);return sum(np.sin(2*np.pi*hz(m)*t)*(t>i*.045)*np.exp(-np.maximum(0,t-i*.045)*9) for i,m in enumerate([86,90,93,98]))
def thump(f,d=.3):
    t=T(d);return np.sin(2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*40)))/SR)*np.exp(-t*15)*np.minimum(1,t/.004)
# Re mayor: I V vi IV | I V IV V | vi IV V I
D,A,Bm,G=[50,57,62,66],[49,57,61,64],[47,54,62,66],[43,55,59,62]
CH=[D,A,Bm,G,D,A,G,A,Bm,G,A,D]; BL=[78,76,74,79,81,76,79,81,78,83,81,86]
put(pad(D,H+.4),0,.022,0,.5)
for i in range(5): put(pluck(74 if i<4 else 81,.5),i*Q,.09,(-1)**i*.3,.4)   # tic-tac
for k,c in enumerate(CH):
    t=H+k*W; put(pad(c,W+.5),t-.1,.026,0,.5); put(bell(BL[k]),t,.15,0,.55); put(pop(),t+.2,.16,0,.2); put(shim(),t+.3,.018,.3,.6)
    put(pluck(c[0],1.8),t,.2,0,.15); put(pluck(c[0],1.2),t+2*Q,.12,0,.15)
    ar=[c[1],c[2],c[3],c[2]+12,c[3]+12,c[2]+12,c[3],c[2]]
    for j,m in enumerate(ar): put(pluck(m+12),t+j*Q/2,.055+.02*(j%2==0)+.002*k,(-1)**j*.45,.4)
    if k>=3:
        for j in range(8): x=rng.standard_normal(int(.05*SR));x=np.diff(x,prepend=0)*np.exp(-T(.05)*90);put(x,t+j*Q/2,.012+.008*(j%2),.25,.1)
put(pad([50,57,62,66,69],B-END+.6),END,.026,0,.6)
for i,m in enumerate([74,78,81,86,90,93,98]): put(bell(m,2.5),END+.1+i*.13,.05,i/3.5-1,.7)
put(pad([43,55,59,62,66],2.1),B-.1,.026,0,.6); put(pad([50,57,62,66,69],DUR-B-1.7),B+1.75,.028,0,.6)
put(bell(83),B,.1,0,.6); put(bell(86,4),B+1.875,.13,0,.7)
b=END+1.3
while b<DUR-.7: put(thump(58),b,.42,0,.05); put(thump(74),b+.24,.26,0,.05); b+=.9375   # 64 latidos/min
ir_t=T(2.4); ir=rng.standard_normal((len(ir_t),2))*np.exp(-ir_t*2.6)[:,None]; ir[:int(.012*SR)]=0
ir=np.cumsum(ir,0)-np.pad(np.cumsum(ir,0),((9,0),(0,0)))[:-9]; ir/=np.sqrt((ir**2).sum(0))
L=2**int(np.ceil(np.log2(n+len(ir)))); rv=np.fft.irfft(np.fft.rfft(wet,L,0)*np.fft.rfft(ir,L,0),L,0)[:n]
x=dry+rv*.8; t=np.arange(n)/SR; x*=np.clip((DUR-t)/.9,0,1)[:,None]; x=np.tanh(x/np.abs(x).max()*1.5)*.85
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
