# Efectos suaves sintetizados (sin música): uso python3 sonido.py salida.wav
import numpy as np,wave,sys
R=48000;D=25;a=np.zeros(R*D+R)
def add(t,s,g): i=int(t*R);a[i:i+len(s)]+=s*g
def tono(f,d,k): x=np.arange(int(d*R))/R;return np.sin(2*np.pi*f*x)*np.exp(-x*k)*np.minimum(1,x/.004)
def pop(t,f=620,g=.16):
    x=np.arange(int(.12*R))/R;add(t,np.sin(2*np.pi*(f*x+f*.25*x*np.exp(-x*40)))*np.exp(-x*38)*np.minimum(1,x/.003),g)
def lat(t,g=.42):
    for dt,f,v in((.05,72,1),(.31,60,.7)): add(t+dt,tono(f,.3,17)+.35*tono(f*2,.3,24),g*v)
def camp(t,fs,g=.09):
    for i,f in enumerate(fs): add(t+i*.09,tono(f,1.4,3.6)+.25*tono(2*f,1.4,6),g)
for t in(.35,1.15,2.2): lat(t)
E=[523,587,659,784,880,988,1047,1175]
for i in range(8): pop(4.6+i*.2,E[i],.1)
camp(6.4,[784,1047])
for i in range(12): pop(8.15+i*.108,1500,.022)
pop(9.85,440,.2);pop(10.95,700,.12)
for t in(11.9,12.8): camp(t,[880,1175],.06)
for i,t in enumerate((14.1,14.5,14.9,15.3)): pop(t,560+i*70)
for i in range(8): pop(15.5+i*.12,700+i*55,.08)
camp(17.3,[784,988,1175,1568]);
for t in(18,19,21,22.1,23.2): lat(t)
a=a[:R*D];a[-R//2:]*=np.linspace(1,0,R//2);a=np.tanh(a);a*=.5/abs(a).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((a*32767).astype('<i2').tobytes())
