import numpy as np,subprocess,wave,re
from plan import SEG,SRC,DUR,N,o
R=48000
def rd(p,af='anull'):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
L=int(DUR*R);v=np.zeros(L+R,np.float32);p=0
for k,a,b in SEG:
    x=rd(SRC[k],'highpass=f=85,afftdn=nr=10:nf=-35');s=x[int(a/30*R):int(b/30*R)].copy()
    e=np.sqrt((s[:len(s)//2400*2400].reshape(-1,2400)**2).mean(1));s*=.12/np.sqrt((e[e>np.percentile(e,40)]**2).mean())
    n=int(.02*R);s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);v[p:p+len(s)]+=s;p+=round((b-a)/30*R)
S={k:rd(f'sfx/{k}.wav') for k in('typing','whoosh','pop','pop2','ding','chime','sparkle')}
fx=np.zeros(L+4*R,np.float32)
def put(k,at,g): s=S[k];i=int(max(0,at)*R);fx[i:i+len(s)]+=s*g
n=int(1.5*R);S['typing']=S['typing'][:n];S['typing'][-7200:]*=np.linspace(1,0,7200);put('typing',.02,.2)
for a in(o('ddf',2.92),o('ddf',3.35),o('330',9.5),o('330',10.75),o('c46',7.0)):put('whoosh',a-.08,.3)
P=[('ddf',.62),('ddf',1.5),('c46',.72),('c46',3.45),('c46',4.28),('c46',5.4),('c46',6.4),('c46',8.92),('c46',9.6),('c46',10.5),('87a',.3),('330',3.3),('330',4.55),('330',6.95),('129',.12),('129',2.8)]
for i,(k,t) in enumerate(P):put('pop' if i%2==0 else 'pop2',o(k,t),.26)
for k,t in(('87a',2.42),('87a',4.5),('87a',9.3),('330',.4)):put('ding',o(k,t),.18)
put('sparkle',o('330',7.7),.12);put('chime',o('129',4.05),.25)
fx=fx[:L];fx[-9600:]*=np.linspace(1,0,9600)
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
wr('v.wav',v[:L]);wr('fx.wav',fx)
c='[0]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[a];[a][1]amix=inputs=2:normalize=0'
q=subprocess.run(['ffmpeg','-hide_banner','-i','v.wav','-i','fx.wav','-filter_complex',c+',loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
import json;m=json.loads(q[q.rindex('{'):q.rindex('}')+1]);print(m)
subprocess.run(['ffmpeg','-v','error','-y','-i','v.wav','-i','fx.wav','-filter_complex',c+f",loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,pan=stereo|c0=c0|c1=c0",'mix.wav'],check=True)
