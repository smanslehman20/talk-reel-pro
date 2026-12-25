import json,subprocess,numpy as np
from scipy.signal import butter,sosfilt
SR=48000;K=json.load(open('keep.json'));I=json.load(open('info.json'))
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',json.load(open('project.json'))['src'],'-vn','-af','highpass=f=75,afftdn=nr=8:nf=-45,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=160','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32)
L=int(I['TOT']/30*SR);v=np.zeros(L);p=0;fd=int(.015*SR)
for s,e in K:
    n=round((e-s)*30)*SR//30;x=a[int(s*SR):][:n].copy();r=np.linspace(0,1,fd);x[:fd]*=r;x[-fd:]*=r[::-1];v[p:p+n]=x;p+=n
rng=np.random.default_rng(3)
def noise(d,lo,hi,env):
    n=int(d*SR);t=np.linspace(0,1,n);return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),rng.standard_normal(n))*env(t)
wh=noise(.42,400,3800,lambda t:np.sin(np.pi*t**.8)**3)
up=noise(.5,250,1800,lambda t:np.sin(np.pi*t**.7)**3)
zm=noise(.7,120,900,lambda t:np.exp(-5*t)*np.minimum(1,t*25))*1.6
tk=noise(.06,1500,5000,lambda t:np.exp(-9*t))
fx=np.zeros(L+SR*2)
def put(x,f,g):
    i=max(0,int(f/30*SR));fx[i:i+len(x)]+=x*g/np.abs(x).max()
for f,tr,k,ln,nn,it in I['C']:
    if tr=='whip':put(wh,f-2,.17)
    if tr in('up','circle'):put(up,f-1,.16)
    if tr=='zoom':put(zm,f,.22)
    for s,t in ln:
        if s=='b':put(tk,t,.05)
    for t in nn:put(zm,t,.13)
    for t in it:put(tk,t,.09)
import scipy.io.wavfile as w
w.write('voice.wav',SR,v.astype(np.float32));w.write('fx.wav',SR,fx[:L].astype(np.float32))
