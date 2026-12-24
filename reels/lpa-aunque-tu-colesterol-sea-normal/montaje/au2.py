import re
s=open('au.py').read();s=s[:s.index("for i in range(16)")]
exec(s)
def S(n):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'../sfx/{n}.wav','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    x/=abs(x).max();on=np.argmax(abs(x)>.06);return x[max(0,on-240):]
lib={}
def P(n,at,db,cut=None,peak=False):
    x=lib.setdefault(n,S(n)).copy()
    if cut: x=x[:int(cut*R)];k=min(len(x),int(.15*R));x[-k:]*=np.linspace(1,0,k)
    if peak: at-=np.argmax(np.convolve(abs(x),np.ones(960)/960,'same'))/R
    i=max(0,int(at*R));x=x[:len(fx)-i];fx[i:i+len(x)]+=x*10**((db+2)/20)
# (sonido, segundo, nivel dB pico; la voz ronda -6)
P('tecl',.03,-6,1.45)
P('pop3',1.17,-16);P('ding',1.55,-21)
P('wh1',2.8,-15,peak=True);P('wh2',3.12,-15,peak=True);P('lat',3.3,-13,1.5)
P('wh2',6.05,-14,peak=True);P('thud',6.95,-13)
P('pop1',7.57,-15);P('pop2',8.12,-15);P('pop3',9.62,-16)
P('pop1',11.12,-17);P('creak',12.45,-21,1.1);P('thud',13.05,-12);P('pop3',14.02,-17)
P('pop1',16.57,-16);P('wh2',17.75,-19,peak=True)
for a in(17.85,19.72,21.77):P('dial',a,-16)
P('ding',18.47,-20);P('pop2',21.02,-17);P('thud',23.22,-13)
P('wh1',24.45,-15,peak=True);P('wh2',24.9,-15,peak=True)
P('pop1',26.47,-17);P('lapiz',26.75,-16);P('pop3',29.62,-17);P('foto',30.45,-15);P('foto',31.05,-15)
P('rev',33.5,-21,peak=True)
for i in range(4):P('lapiz',34.35+.5*i,-14)
P('pop1',37.37,-16);P('lat',39.1,-13,1.1);P('pop2',40.27,-16);P('pop3',41.12,-17)
P('wh1',42.3,-15,peak=True);P('wh2',42.75,-15,peak=True)
P('chime',43.98,-17);P('pop1',44.25,-15);P('click',44.95,-20)
wr('v2.wav',v[:int(DUR*R)]);wr('fx2.wav',fx[:int(DUR*R)])
