"""Synthesize the original loops and bell. Only needed to regenerate assets."""
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
r=22050
rng=np.random.default_rng(14)
t=np.arange(r*24)/r
def band(low,high):
    x=sosfilt(butter(3,[low,high],fs=r,btype='bandpass',output='sos'),rng.normal(size=len(t)))
    return x/x.std()
def tone(x,f):return np.sin(2*np.pi*x*f)
def events(count,typ):
    y=t*0
    for i in range(count):
        start=rng.integers(0,len(y)-r)
        x=t[:r]
        f=rng.uniform(.65,1.4)
        if typ==0:z=tone(x,1400*f)*np.exp(-x*85)
        elif typ==1:z=rng.normal(size=r)*np.exp(-x*130*f)
        elif typ==2:z=sum(tone(x,f*k)*np.exp(-x*8) for k in (800,1777,2600))*.25
        else:z=tone(x,2400*f+800*x)*np.sin(14*x)**4*np.exp(-x*5)
        y[start:start+r]+=z*rng.random()
    return y
def save(i,x):
    x=x/max(abs(x))
    x[:500]*=np.linspace(0,1,500)
    x[-500:]*=np.linspace(1,0,500)
    write('assets/'+str(i)+'.wav',r,(x*30000).astype('int16'))
save(0,band(400,8000)+band(70,600)+events(2200,0)*3)
save(1,band(45,210)+.2*band(300,2600)+events(330,1)*5)
save(2,band(90,350)+.35*band(400,1500)*(1+.5*tone(t,.5))+.13*band(1800,6000)+events(24,2)*6)
save(3,band(120,1900)*(.7+.3*tone(t,.125))+events(32,3)*7)
save(4,sosfilt(butter(1,35,fs=r,output='sos'),rng.normal(size=len(t))))
x=t[:r*3]
save(5,(tone(x,523)+tone(x,784)*.6+tone(x,1046)*.25)*np.exp(-2*x))

