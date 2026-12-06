# Original music bed in code, ducked under the voice. No samples, no licences needed.
# Usage: python3 music.py <voice.wav> <out.wav> <seconds> <mood: lofi|electro|piano|marimba> [seed]
import sys,numpy as np,soundfile as sf
voice_path,out,total,mood=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4];seed=int(sys.argv[5]) if len(sys.argv)>5 else 1
sr=24000;N=int(total*sr);t=np.arange(N)/sr;rng=np.random.default_rng(seed)
m2f=lambda m:440*2**((m-69)/12)
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i in range(len(x)):acc+=a*(x[i]-acc);y[i]=acc
    return y
def add(buf,s,w):
    s=int(s*sr)
    if s>=N:return
    n=min(len(w),N-s);buf[s:s+n]+=w[:n]
def tone(f,dur,kind):
    tt=np.arange(int(dur*sr))/sr
    if kind=='saw':w=sum(np.sin(2*np.pi*f*k*tt)/k for k in range(1,9));env=np.minimum(1,tt/0.05)*np.minimum(1,np.maximum(0,dur-tt)/0.1)
    elif kind=='sq':w=sum(np.sin(2*np.pi*f*k*tt)/k for k in (1,3,5,7));env=np.exp(-tt*10)
    elif kind=='piano':w=sum(np.sin(2*np.pi*f*k*(1+0.0004*k*k)*tt)*a*np.exp(-tt*(1.2+k*0.9)) for k,a in [(1,1),(2,.5),(3,.25),(4,.12),(5,.06)]);env=np.minimum(1,tt/0.004)
    elif kind=='marimba':w=np.sin(2*np.pi*f*tt)+0.35*np.sin(2*np.pi*f*3.93*tt)*np.exp(-tt*30);env=np.exp(-tt*9)*np.minimum(1,tt/0.002)
    elif kind=='pad':w=sum(np.sin(2*np.pi*f*d*tt+rng.random()*6)/k for k,d in [(1,1),(1.6,1.003),(2.4,2.0),(4,3.0)]);env=np.minimum(1,tt/0.35)*np.minimum(1,np.maximum(0,dur-tt)/0.4)
    elif kind=='pluck':w=np.sin(2*np.pi*f*tt)+0.3*np.sin(4*np.pi*f*tt);env=np.exp(-tt*7)
    elif kind=='bass':w=np.sin(2*np.pi*f*tt)+0.25*np.sin(4*np.pi*f*tt);env=np.exp(-tt*2.2)*np.minimum(1,tt/0.01)
    return w*env
def kick(amp):
    tt=np.arange(int(0.3*sr))/sr;f=45+110*np.exp(-tt*30);return amp*np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-tt*10)
def noise(dur,dec,amp,hp=True):
    n=int(dur*sr);z=rng.standard_normal(n)
    if hp:z=np.diff(z,prepend=0)
    return amp*z*np.exp(-np.arange(n)/sr*dec)
mus=np.zeros(N);pad=np.zeros(N)
if mood=='lofi':
    bpm=98;b=60/bpm;bar=4*b;prog=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]];roots=[36,33,41,43]
    for i in range(int(total/bar)+1):
        st=i*bar;ch=prog[i%4]
        for m_ in ch:add(mus,st,0.05*tone(m2f(m_),bar+0.2,'pad'))
        add(mus,st,0.22*tone(m2f(roots[i%4]),b*1.5,'bass'));add(mus,st+b*2.5,0.16*tone(m2f(roots[i%4]),b*1.2,'bass'))
        arp=[ch[0]+12,ch[2]+12,ch[1]+12,ch[3]+12,ch[2]+12,ch[1]+12,ch[3]+12,ch[2]+24]
        for j,m_ in enumerate(arp):
            if rng.random()<0.85:add(mus,st+j*b/2,0.045*tone(m2f(m_),b*0.9,'pluck'))
        for k in range(4):
            if k in(0,2):add(mus,st+k*b,kick(0.35))
            if k in(1,3):add(mus,st+k*b,noise(0.18,22,0.08,False))
            for h in(0,0.5):add(mus,st+(k+h)*b,noise(0.04,90,0.025))
    mus=lp(mus,0.35)
elif mood=='electro':
    bpm=118;b=60/bpm;bar=4*b;prog=[[57,60,64],[53,57,60],[48,52,55,60],[55,59,62]];roots=[33,29,36,31]
    for i in range(int(total/bar)+1):
        st=i*bar;ch=prog[i%4]
        for m in ch:add(pad,st,0.05*tone(m2f(m),bar,'saw'))
        for k in range(4):
            add(mus,st+k*b,kick(0.5))
            if k in(1,3):add(mus,st+k*b,noise(0.2,18,0.16))
            add(mus,st+(k+0.5)*b,noise(0.12,35,0.05))
            add(mus,st+(k+0.5)*b,0.2*tone(m2f(roots[i%4]),b*0.45,'bass'))
        arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]*4
        for j,m in enumerate(arp):add(mus,st+j*b/4,0.035*tone(m2f(m),b/4,'sq'))
    pump=1-0.6*np.exp(-((t%b))*9);pad=lp(pad,0.12)*pump;mus=mus+pad
elif mood=='piano':
    bpm=72;b=60/bpm;bar=4*b;prog=[[48,55,64,71],[47,55,62,67],[45,52,60,67],[41,48,57,64]]
    for i in range(int(total/bar)+1):
        st=i*bar;ch=prog[i%4]
        add(mus,st,0.25*tone(m2f(ch[0]-12),bar*1.2,'piano'))
        pat=[ch[0],ch[1],ch[2],ch[3],ch[2],ch[1],ch[2],ch[3]]
        for j,m in enumerate(pat):add(mus,st+j*b/2+rng.random()*0.012,0.11*tone(m2f(m+12),2.5,'piano'))
        if i%2==1:
            for j,m in enumerate([ch[3]+24,ch[2]+24]):add(mus,st+b*(1+2*j),0.07*tone(m2f(m),2.5,'piano'))
    mus=lp(mus,0.5)
else:
    bpm=108;b=60/bpm;bar=4*b;prog=[[60,64,67],[65,69,72],[67,71,74],[60,64,67]];roots=[36,41,43,36];pent=[72,74,76,79,81]
    for i in range(int(total/bar)+1):
        st=i*bar;ch=prog[i%4]
        for k in range(4):
            add(mus,st+k*b,0.18*tone(m2f(roots[i%4]),b*0.6,'bass') if k in(0,2) else np.zeros(1))
            if k in(1,3):add(mus,st+k*b,noise(0.15,25,0.13)+np.pad(noise(0.138,25,0.1),(int(0.012*sr),0))[:int(0.15*sr)])
            for h in(0,0.5):add(mus,st+(k+h)*b,noise(0.06,60,0.035))
        for j in range(8):
            m=ch[j%3]+12 if j%2==0 else pent[rng.integers(5)]
            if rng.random()<0.9:add(mus,st+j*b/2,0.13*tone(m2f(m),0.6,'marimba'))
fade=np.minimum(1,t/0.8)*np.minimum(1,(total-t)/1.5);mus*=fade;mus/=np.abs(mus).max()
v,_=sf.read(voice_path);v=v[:N] if len(v)>=N else np.pad(v,(0,N-len(v)))
env=np.convolve(np.abs(v),np.ones(int(0.05*sr))/(0.05*sr),'same');talk=np.convolve((env>0.01).astype(float),np.ones(int(0.25*sr))/(0.25*sr),'same')
gain=0.20*(1-talk)+0.09*talk;mix=v+mus*gain;mix/=max(1e-6,np.abs(mix).max()/0.89)
sf.write(out,mix,sr);print(mood,'ok')
