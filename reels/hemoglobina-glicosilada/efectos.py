# sonidos suaves sintetizados -> sfx.wav
import numpy as np,wave
R=48000;x=np.zeros(int(R*56.2));g=np.random.default_rng(3)
def put(t,s):
    i=int(t*R);s=s[:len(x)-i];x[i:i+len(s)]+=s
def pop(t,f=520,v=.10):
    q=np.arange(int(.11*R))/R;put(t,v*np.sin(2*np.pi*(f*q+900*q*q))*np.exp(-q*38)*np.minimum(1,q*600))
def whoosh(t,v=.05,d=.38):
    n=int(d*R);w=g.standard_normal(n);k=np.hanning(60);w=np.convolve(w,k/k.sum()*3,'same');put(max(0,t-.12),v*w*np.sin(np.pi*np.arange(n)/n)**2)
def click(t,v=.035):
    n=int(.018*R);put(t,v*g.standard_normal(n)*np.exp(-np.arange(n)/R*350))
def ding(t,v=.06):
    q=np.arange(int(.9*R))/R
    for f,a in((1046,1),(1568,.6),(2093,.3)):put(t,v*a*np.sin(2*np.pi*f*q)*np.exp(-q*5)*np.minimum(1,q*400))
for t in(1.95,5.04,8.4,16.2,20.0,23.75,30.3,35.95,46.25,49.5,50.9):whoosh(t)
for i,t in enumerate((3.42,5.3,8.7,12.9,18.9,24.95,27.15,30.35,39.55,43.4,47.05,48.3,53.3)):pop(t,460+40*(i%4))
for a,b,n in((2.1,3.3,16),(20.35,21.7,18),(53.5,54.6,14)):
    for t in np.linspace(a,b,n):click(t+g.uniform(-.012,.012))
click(13.84,.16);click(13.91,.12)
for t in(22.3,36.6,48.35):ding(t)
w=wave.open("sfx.wav","w");w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x.clip(-1,1)*32767).astype('<i2').tobytes())
