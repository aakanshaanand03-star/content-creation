import numpy as np, soundfile as sf
SR=48000; T=30.0; N=int(SR*T); t=np.arange(N)/SR
DUR=[3.31,2.89,2.44,4.68,2.68,2.4,2.63,2.1,2.75,4.12]; ST=np.concatenate([[0],np.cumsum(DUR)[:-1]])
rng=np.random.default_rng(1)
def lp(x,a):  # one-pole lowpass, a in (0,1) per-sample or array
    y=np.zeros_like(x); s=0.0; a=np.broadcast_to(a,x.shape)
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def env(n,att,rel):
    e=np.ones(n); a=int(att*SR); r=int(rel*SR)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
mix=np.zeros((N,2))
def add(sig,start,gain=1.0,pan=0.0):
    i=int(start*SR); n=min(len(sig),N-i)
    if n<=0: return
    l=np.sqrt((1-pan)/2); r=np.sqrt((1+pan)/2)
    mix[i:i+n,0]+=sig[:n]*gain*l*1.414; mix[i:i+n,1]+=sig[:n]*gain*r*1.414
# --- music: warm pad chords + soft plucks ---
mtof=lambda m:440*2**((m-69)/12)
chords=[[57,64,69,72,76],[53,60,65,69,72],[48,55,60,64,67],[55,62,67,71,74]]  # Am F C G
cl=T/8
music=np.zeros(N)
for k in range(8):
    ch=chords[k%4]; n=int(cl*SR)+SR; tt=np.arange(n)/SR; seg=np.zeros(n)
    for m in ch:
        f=mtof(m)
        for det in(-0.15,0.15):
            ph=2*np.pi*f*(1+det/100)*tt
            seg+=(np.sin(ph)+0.3*np.sin(2*ph)+0.12*np.sin(3*ph))
    seg*=env(n,1.2,1.4)/len(ch)/2
    i=int(k*cl*SR); m_=min(n,N-i); music[i:i+m_]+=seg[:m_]
# arpeggio plucks
step=cl/8
for k in range(64):
    ch=chords[(k//8)%4]; m=ch[[0,2,3,4,3,2,1,2][k%8]]+12; f=mtof(m)
    n=int(0.9*SR); tt=np.arange(n)/SR
    p=(np.sin(2*np.pi*f*tt)+0.25*np.sin(4*np.pi*f*tt))*np.exp(-tt*5)
    i=int(k*step*SR); m_=min(n,N-i)
    if m_>0: music[i:i+m_]+=p[:m_]*0.35
# sub pulse
music+=0.25*np.sin(2*np.pi*55*t)*(0.5+0.5*np.sin(2*np.pi*t/cl*2))**4
music=lp(music,0.25)
music*=np.minimum(1,t/1.0)*np.minimum(1,(T-t)/0.6)
mixm=np.stack([music,music],1)
# --- sfx ---
def whoosh(d=0.55,up=True):
    n=int(d*SR); x=rng.standard_normal(n); tt=np.linspace(0,1,n)
    a=(0.02+0.25*(tt if up else 1-tt)**2); y=lp(x,a); y-=lp(y,0.01)
    return y*np.sin(np.pi*tt)**2*0.9
for k in range(1,10): add(whoosh(),ST[k]-0.3,0.55,pan=(-0.4 if k%2 else 0.4))
def bell(f,d=1.6):
    n=int(d*SR); tt=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*h*tt)*np.exp(-tt*(2+h)) for h,a in[(1,1),(2.01,.5),(3.02,.25),(4.2,.12)])
add(bell(880),0.05,0.18,-0.2); add(bell(1318.5),0.3,0.14,0.2)
# water pour scene 5 -> 6
s5=ST[4]; d=DUR[4]+0.6; n=int(d*SR); x=rng.standard_normal(n)
pour=lp(x,0.35)-lp(x,0.03); pour*=env(n,0.08,0.5)*(0.8+0.2*np.sin(2*np.pi*7*np.arange(n)/SR))
add(pour,s5+0.05,0.35)
for k in range(40):
    bn=int(0.05*SR); tt=np.arange(bn)/SR; f0=rng.uniform(400,1100)
    b=np.sin(2*np.pi*(f0*tt+f0*6*tt*tt))*np.exp(-tt*70)
    add(b,s5+0.2+rng.uniform(0,DUR[4]+0.3),0.12,rng.uniform(-.5,.5))
# heartbeat / thump scene 7
def thump():
    n=int(0.35*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*(60*tt-40*tt*tt))*np.exp(-tt*12)
for off in (0.2,0.45,1.1,1.35): add(thump(),ST[6]+off,0.9)
# zap at brain light-up
n=int(.5*SR); tt=np.arange(n)/SR; zap=lp(rng.standard_normal(n),0.6)*np.exp(-tt*8)*np.sin(2*np.pi*(2000*tt))
add(zap,ST[6]+1.5,0.12)
# shimmer on metabolism + glass sparkle + save chime
for k,base in enumerate([ST[8]+0.2, ST[9]+0.4]):
    for j,f in enumerate([1568,1976,2349,2637]): add(bell(f,1.0),base+j*0.07,0.05)
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(bell(f,1.4),ST[9]+2.35+j*0.06,0.12,(j-1.5)*0.2)
# --- voice ---
SP=[2.71,2.29,1.84,4.08,1.48,1.8,2.03,1.5,2.15,2.94]
vo=np.zeros(N)
for k in range(10):
    v,sr=sf.read(f"vo{k}.wav"); 
    v=np.interp(np.arange(int(len(v)*SR/sr))*sr/SR,np.arange(len(v)),v)
    i=int((ST[k]+0.25)*SR); m_=min(len(v),N-i); vo[i:i+m_]+=v[:m_]
vo/=np.abs(vo).max()
# ducking of music under voice
vEnv=lp(np.abs(vo),0.0008); duck=1-0.45*np.clip(vEnv/vEnv.max()*3,0,1)
out=mixm*0.32*duck[:,None]+mix+np.stack([vo,vo],1)*0.9
out/=np.abs(out).max()*1.05
sf.write("soundtrack.wav",out,SR)
print("ok",out.shape)
