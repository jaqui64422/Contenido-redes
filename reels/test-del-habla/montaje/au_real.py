import numpy as np,subprocess,wave
from plan import END
R=48000;SF='../sfx/'
def rd(p):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
v=rd('v.wav');N=int(END*R);v=np.pad(v,(0,max(0,N-len(v))))[:N]
S={k:rd(SF+k+'.wav') for k in('typing','whoosh','pop','pop2','ding','chime','sparkle')}
fx=np.zeros(N+3*R,np.float32)
def put(s,at,k): i=int(at*R);fx[i:i+len(s)]+=s*k
ty=S['typing'][:int(1.95*R)].copy();n=int(.15*R);ty[-n:]*=np.linspace(1,0,n);put(ty,0.02,.22)
for a in(2.66,3.2,6.75,7.6,16.9,17.85,29.08,29.55,39.55,40.28):put(S['whoosh'],a-.08,.32)
for i,a in enumerate((4.85,5.8,8.32,10.62,12.66,19.12,24.06,31.62,32.1,33.4,34.24,36.12,40.85,41.65,42.45,44.62)):put(S['pop' if i%2==0 else 'pop2'],a,.28)
for a in(15.12,21.45,26.85):put(S['ding'],a,.2)
put(S['sparkle'],46.45,.16);put(S['chime'],46.6,.3)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('fx_real.wav',fx[:N])
