import numpy as np,subprocess,wave
R=48000;END=32.07;N=int(END*R)
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def wr(n,s):
    w=wave.open(n,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(s,-1,1)*32767).astype(np.int16).tobytes())
# ── música: Noche de paz (Gruber, 1818, dominio público) en caja de música ──
nf=lambda n:440*2**((n-69)/12)
C4,D4,E4,F4,G4,A4,B4,C5,D5,E5,F5=60,62,64,65,67,69,71,72,74,76,77
M=[(G4,1.5),(A4,.5),(G4,1),(E4,3),(G4,1.5),(A4,.5),(G4,1),(E4,3),(D5,2),(D5,1),(B4,3),(C5,2),(C5,1),(G4,3),
   (D5,2),(D5,1),(F5,1.5),(D5,.5),(B4,1),(C5,3),(E5,3),(C5,1),(G4,1),(E4,1),(G4,1.5),(F4,.5),(D4,1),(C4,6)]
CH=['C','C','C','C','G','G','C','C','G','G','C','C','C','G','C','C']
CHN={'C':[48,55,60,64],'G':[43,55,59,65],'F':[41,53,57,60]}
bt=60/88;mus=np.zeros(N+5*R)
def tine(f,dur,amp):
    n=int(min(dur+1.6,3)*R);t=np.arange(n)/R
    s=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*9))*np.exp(-t*1.6)
    s[:96]*=np.linspace(0,1,96);return s*amp
t0=.3
for n,d in M:
    s=tine(nf(n+12),d*bt,.16);i=int(t0*R);mus[i:i+len(s)]+=s[:len(mus)-i];t0+=d*bt
for k,c in enumerate(CH):
    i=int((.3+k*3*bt)*R);n=int(3*bt*R*1.15);t=np.arange(n)/R
    env=np.minimum(1,t/.5)*np.minimum(1,(n/R-t)/.6)
    pad=sum(np.sin(2*np.pi*nf(m)*t)+.5*np.sin(2*np.pi*nf(m)*1.003*t) for m in CHN[c])*env*.018
    for j,m in enumerate(CHN[c][1:]):  # arpegio suave
        s=tine(nf(m+12),.4,.045);a=i+int(j*bt*R);mus[a:a+len(s)]+=s
    mus[i:i+n]+=pad
ir=np.random.default_rng(1).standard_normal(int(1.8*R))*np.exp(-np.arange(int(1.8*R))/R*3.2);ir[0]=6
wet=np.convolve(mus,ir)[:len(mus)]*.06;mus=(mus*.7+wet)[:N]
mus*=np.minimum(1,np.arange(N)/R/.8)*np.minimum(1,(END-np.arange(N)/R)/1.5)
wr('music.wav',mus/np.abs(mus).max()*.5)
# ── efectos ──
S={k:rd('../sfx/'+k+'.wav') for k in('typing','whoosh','pop','pop2','sleigh','sleigh2','sparkle','dust','twinkle','bell')}
fx=np.zeros(N+3*R)
def put(s,at,k):i=int(at*R);fx[i:i+len(s)]+=s[:len(fx)-i]*k
ty=S['typing'][:int(1.4*R)].copy();ty[-4800:]*=np.linspace(1,0,4800);put(ty,.02,.14);put(S['typing'][:int(.5*R)],2.35,.14)
def beep(f=1046,d=.12):t=np.arange(int(d*R))/R;return np.sin(2*np.pi*f*t)*np.exp(-t*25)*.5
for a in(.71,1.24,2.04):put(beep(),a,.35)
put(S['dust'],2.9,.35);put(S['twinkle'],4.3,.3);put(S['whoosh'],2.92,.25)
for a in(9.47,9.77,22.02,22.34):put(S['whoosh'],a,.3)
for i,a in enumerate((5.0,11.0,14.96,16.6,17.8,19.96,23.9,26.76)):put(S['pop' if i%2==0 else 'pop2'],a,.28)
put(S['sleigh'],22.1,.35);put(S['sparkle'],22.2,.25);put(S['sleigh2'],29.45,.3);put(S['bell'],29.6,.22)
wr('fx.wav',fx[:N])
