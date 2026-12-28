import numpy as np,subprocess,wave
R=48000;D=1348/30
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','in.mp4','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32)
s=open('past/montaje/au.py').read();rng=np.random.default_rng(1);fx=np.zeros(int(D*R)+2*R,np.float32)
exec(s[s.index('def put('):s.index('for i in range(17)')])
for a in(9.5,9.95,11.4,11.95,36.42,36.8):put(whoosh(),a-.05,.3)
for a in(.55,4.42,6.75,13.05,13.62,14.0,15.6,18.1,20.95,24.5,25.9,26.98,28.8,31.0,33.75,34.11,34.47,34.83,37.55,40.2,41.38):put(pop(),a,.07)
for a in(2.2,22.05,23.65):put(bell(784),a,.045)
for i,f in enumerate((587,784,1175)):put(bell(f),43.45+.13*i,.05)
v=np.pad(v[:int(43.45*R)],(0,int(D*R)-int(43.45*R)));n=int(.06*R);e=int(43.45*R);v[e-n:e]*=np.linspace(1,0,n)
o=v+fx[:len(v)]
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(o,-.95,.95)*32767).astype(np.int16).tobytes())
