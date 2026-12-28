import json,numpy as np,soundfile as sf
sr=48000;d=json.load(open('data.json'));N=int(d['dur']*sr);import librosa
v,_=librosa.load('voz.wav',sr=sr);v=np.pad(v,(0,max(0,N-len(v))))[:N];v/=np.abs(v).max()
m=np.zeros(N+sr*3);bpm=93;b=60/bpm;rng=np.random.default_rng(3)
def put(x,t,g):
    i=int(t*sr)
    if 0<=i<N: m[i:i+len(x)]+=g*x[:len(m)-i]
T=lambda s:np.arange(int(s*sr))/sr
t=T(.32);kick=np.sin(2*np.pi*(46*t+34*(1-np.exp(-t*30))/30*3))*np.exp(-t*11)
t=T(.18);sn=(np.sin(2*np.pi*186*t)+.6*np.sin(2*np.pi*331*t)+.35*np.sin(2*np.pi*523*t))*np.exp(-t*26)
t=T(.035);hat=np.sign(np.sin(2*np.pi*5400*t)*np.sin(2*np.pi*7900*t))*np.exp(-t*160)*.5
def nota(f,s):
    t=T(s);return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.minimum(1,t/.01)*np.exp(-t*2.2)
def tecla(f,s):
    t=T(s);return (np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*2*t)*np.exp(-t*5)))*np.exp(-t*3.2)
R=[73.42,58.27,49.0,55.0];AC=[(220,293.7,349.2),(233.1,293.7,349.2),(196,233.1,293.7),(196,277.2,329.6)]
bar=0;t0=0
while t0<d['dur']:
    r=R[bar%4]
    for x in ((0,1.5,2.25) if bar%2 else (0,2.5,3.25)): put(kick,t0+x*b,.9)
    for x in (1,3): put(sn,t0+x*b,.42)
    for x in range(8): put(hat,t0+(x*.5+(.08 if x%2 else 0))*b,.10 if x%2 else .16)
    for x,q in ((0,1),(1.75,.5),(2.5,1),(3.5,.4)): put(nota(r*(1 if x<3 else 1.5),q*b+.25),t0+x*b,.55)
    if bar%2==0:
        for f in AC[bar%4]: put(tecla(f,1.6),t0+.5*b,.10);put(tecla(f,1.2),t0+2.75*b,.07)
    bar+=1;t0+=4*b
fx=np.zeros(N+sr*3)
def imp(t,g=1,f=52):
    x=T(.7);y=np.sin(2*np.pi*(f*x+60*(1-np.exp(-x*22))/22))*np.exp(-x*6);i=max(0,int(t*sr));fx[i:i+len(y)]+=g*y
def sino(t):
    x=T(1.3);y=sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,a,k in ((880,.5,3),(1320,.3,4),(2217,.2,6),(1760,.25,5)));i=max(0,int(t*sr));fx[i:i+len(y)]+=.33*y
L=d['L'];EV=json.load(open('eventos.json'))
for i in EV['sinos']: sino(L[i][0]-.15);imp(L[i][0]-.1,.8)
for i in EV['impactos']: imp(L[i][0]-.05,.6)
env=np.convolve(np.abs(v),np.ones(sr//8)/(sr//8),'same');duck=1-.45*np.clip(env/.08,0,1)
fade=np.ones(N);fade[-int(.3*sr):]=np.linspace(1,.2,int(.3*sr))
from scipy.signal import butter,sosfilt
m=sosfilt(butter(2,75,'hp',fs=sr,output='sos'),m)
out=v*.9+m[:N]/np.abs(m).max()*.12*duck*fade+fx[:N]*.13
sf.write('mix.wav',out/np.abs(out).max()*.95,sr)
