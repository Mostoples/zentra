import numpy as np,wave,sys
sr=48000;N=sr*15;o=np.zeros((N+sr*8,2));rng=np.random.default_rng(3)
def add(x,t,p=.5,g=1):
    i=int(t*sr);n=min(len(x),len(o)-i);o[i:i+n,0]+=x[:n]*g*np.cos(p*np.pi/2)*1.4;o[i:i+n,1]+=x[:n]*g*np.sin(p*np.pi/2)*1.4
def bell(f,d=3,b=1):
    t=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k/d*5) for m,a,k in((1,1,1),(1.005,.5,1),(2.76,.3*b,2.4),(5.4,.12*b,5)))*np.minimum(1,t/.004)
f=lambda d:262*2**(d//5+[0,240,480,720,960][d%5]/1200)
def heart(g):
    t=np.arange(int(.35*sr))/sr;return g*np.sin(2*np.pi*(38*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*13)
b=60/72
for i in range(16):
    t=i*b
    if t<13.2:add(heart(.55 if i<7 else .32),t);add(heart(.3 if i<7 else .15),t+.2)
mel=[(1.67,2),(2.5,3),(3.33,5),(4.17,4),(5,2),(5.42,5),(5.83,7),(6.25,8),(6.67,7),(7.5,5),(8,3),(8.33,5),(8.75,7),(9.17,9),(9.58,8),(10.2,5),(10.83,4),(11.25,2),(11.67,3),(12.08,5),(12.5,7),(12.92,8)]
for i,(t,d) in enumerate(mel):add(bell(f(d),2.6),t,.3+.4*(i%2),.13);add(bell(f(d-5),3.2,.4),t,.6-.3*(i%2),.07)
for t,g in((2.9,.42),(8,.22),(13.3,.5)):add(bell(f(-10),6,.5),t,.5,g);add(bell(f(-15),7,.3),t,.5,g*.8)
T=np.arange(N)/sr;pad=sum(np.sin(2*np.pi*f(d)*T+p)*(.5+.5*np.sin(2*np.pi*T*r+p)) for d,p,r in((-10,0,.11),(-8,1,.07),(-7,2,.09),(-5,3,.13),(-3,4,.05)))*.028*np.minimum(1,T/2);add(pad,0)
for t in(2.4,5.0,7.7,9.9,11.7,12.95):
    n=int(.55*sr);x=rng.normal(size=n);x=np.convolve(x,np.ones(24)/24,'same')*np.linspace(0,1,n)**2.5;add(x,t-.1,.5,.16)
L=int(2.6*sr);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/sr*2.6)[:,None];ir/=np.sqrt((ir**2).sum(0));M=len(o)+L
wet=np.fft.irfft(np.fft.rfft(o,M,axis=0)*np.fft.rfft(ir,M,axis=0),M,axis=0)[:N];x=o[:N]+wet*.38;x[-int(.7*sr):]*=np.linspace(1,0,int(.7*sr))[:,None];x=np.tanh(x*1.2);x/=abs(x).max()*1.12
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
