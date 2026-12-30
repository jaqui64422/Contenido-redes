# Audio 100 % sintetizado (sin derechos de terceros): latidos, pitido, campanas y fuegos.
import numpy as np, sys, wave
R=48000; D=16.2; n=int(R*D); L=np.zeros(n); Q=np.zeros(n); W=np.zeros(n); rng=np.random.default_rng(4)
def add(x,t,g=1,pan=0,wet=0):
    i=int(t*R); x=x[:max(0,n-i)]*g; j=i+len(x)
    L[i:j]+=x*(1-max(pan,0)); Q[i:j]+=x*(1+min(pan,0)); W[i:j]+=x*wet
T=lambda d:np.arange(int(d*R))/R
def thump(f,d):
    t=T(.4); ph=2*np.pi*(f*t+f*.9*.03*(1-np.exp(-t/.03)))
    return (np.sin(ph)+.55*np.sin(2*ph)+.3*np.sin(3*ph))*np.exp(-t/d)*(1-np.exp(-t/.004))
def bell(f,d=1.6):
    t=T(d*2.2); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k/d) for m,a,k in((1,1,2.4),(2,.4,4),(3.01,.18,7),(5.02,.07,11)))*(1-np.exp(-t/.003))
def pad(fs,d):
    t=T(d); e=np.minimum(1,t/1.0)*np.minimum(1,(d-t)/1.0)
    return e*sum(np.sin(2*np.pi*f*q*t+q)*a for f in fs for q,a in((1,1),(1.004,.7),(2.001,.22),(.998,.7)))/len(fs)
def noise(d,lo,hi):
    m=int(d*R); s=np.fft.rfft(rng.standard_normal(m)); f=np.fft.rfftfreq(m,1/R); s*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); x=np.fft.irfft(s,m); return x/np.abs(x).max()
N=lambda m:440*2**((m-69)/12)
for k in range(18):
    b=.3+.9*k; g=.62 if b<4 else .4 if b<8.5 else .3
    add(thump(62,.085),b,g); add(thump(78,.055),b+.27,g*.6)
    if 4.7<b<8.5:
        t=T(.13); add(np.sin(2*np.pi*N(79)*t)*np.sin(np.pi*t/.13)**.6,b,.07,0,.6)
for t0,d,c in((0,5.2,(48,55,60,64)),(4.4,2.8,(45,52,60,64)),(6.4,3.2,(43,50,59,62,65)),(8.7,2.6,(48,55,64,67,72)),(10.5,2.7,(45,52,60,64,72)),(12.3,2.7,(41,53,60,65,69)),(14.0,2.2,(48,55,64,67,72))):
    add(pad([N(m) for m in c],d),t0,.13 if t0<8 else .19,0,.5)
t=T(1.7); add(noise(1.7,500,5000)*np.sin(np.pi*np.minimum(1,t/1.7))**3,3.35,.16,0,.4)
for i,m in enumerate((72,76,79,84,88)): add(bell(N(m)),3.5+i*.16,.06,.4*(-1)**i,.8)
S=.225 # corcheas atadas al latido
seq=[(9,(72,76,79,84,88,84,79,76)),(10.8,(69,72,76,81,84,81,76,72)),(12.6,(69,72,77,81,84,81,77,72)),(14.4,(72,76,79,84,88,91,96))]
for t0,ms in seq:
    for i,m in enumerate(ms): add(bell(N(m)),t0+i*S,.12 if i%4 else .17,.35*np.sin(i*2.1),.8)
for b,p in((9,0),(9.9,-.4),(10.8,0),(11.7,.4),(12.6,0),(13.5,-.4),(14.4,0),(15.3,.4)):
    t=T(.55); add(np.sin(2*np.pi*(500*t+900*t*t))*np.sin(np.pi*t/.55)**2,b-.58,.022,p,.6)
    t=T(1.2); add(noise(1.2,60,900)*np.exp(-t/.13),b,.3,p,.6)
    c=noise(1.3,2500,9000)*(rng.random(int(1.3*R))<.004); c=np.convolve(c,np.exp(-np.arange(240)/50),'same'); t=T(1.3); add(c/np.abs(c).max()*np.sin(np.pi*t/1.3),b+.25,.05,p,.5)
def rev():
    m=int(1.8*R); h=rng.standard_normal(m)*np.exp(-np.arange(m)/R/.42); h/=np.sqrt((h**2).sum()); k=n+m
    y=np.fft.irfft(np.fft.rfft(W,k)*np.fft.rfft(h,k),k)[:n]; return y
o=np.stack([L+.4*rev(),Q+.4*rev()],1); o=np.tanh(o*1.5); o*=.84/np.abs(o).max()
f=int(.7*R); o[-f:]*=np.linspace(1,0,f)[:,None]**1.5
with wave.open(sys.argv[1],'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype('<i2').tobytes())
