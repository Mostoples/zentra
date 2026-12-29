# Musik sintetis film (tangga nada slendro mendekati, 72 bpm, 40 dtk) + suara Tara -> keluaran wav
import numpy as np,wave,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sr=48000;L=40;N=sr*L;o=np.zeros((N+sr*9,2));rng=np.random.default_rng(3)
def add(x,t,p=.5,g=1):
    i=int(t*sr);n=min(len(x),len(o)-i);o[i:i+n,0]+=x[:n]*g*np.cos(p*np.pi/2)*1.4;o[i:i+n,1]+=x[:n]*g*np.sin(p*np.pi/2)*1.4
def bell(f,d=3,b=1):
    t=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k/d*5) for m,a,k in((1,1,1),(1.005,.5,1),(2.76,.3*b,2.4),(5.4,.12*b,5)))*np.minimum(1,t/.004)
f=lambda d:262*2**(d//5+[0,240,480,720,960][d%5]/1200)
def heart(g):t=np.arange(int(.35*sr))/sr;return g*np.sin(2*np.pi*(38*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*13)
def kendang(h,g):t=np.arange(int(.22*sr))/sr;return g*(np.sin(2*np.pi*(h*t+1.6*(1-np.exp(-t*45))))*np.exp(-t*19)+.12*rng.normal(size=len(t))*np.exp(-t*140))
def tetes(g):t=np.arange(int(.18*sr))/sr;return g*np.sin(2*np.pi*(700*t+2600*t*t))*np.exp(-t*28)
def suling(f0,d,g):
    t=np.arange(int(d*sr))/sr;e=np.minimum(1,t/.18)*np.minimum(1,(d-t)/.35);ph=2*np.pi*np.cumsum(f0*(1+.007*np.sin(2*np.pi*5.1*t)*np.minimum(1,t/.7)))/sr;nz=np.convolve(rng.normal(size=len(t)),np.ones(9)/9,'same');return g*e*(np.sin(ph)+.18*np.sin(2*ph)+.05*np.sin(3*ph)+.10*nz)
b=60/72
for i in range(47):
    t=i*b;g=.55 if t<12.5 else .34;add(heart(g),t);add(heart(g*.5),t+.2)
for t,p in((.4,.2),(1.3,.75),(2.35,.4),(4.1,.85),(5.3,.3)):add(tetes(.13),t,p)
P=[2,3,5,4,2,5,7,8,7,5,3,5,7,9,8,5]
for i in range(int(33/(b/2))):
    t=i*b/2
    if t<3.3:continue
    d=P[(i*3+i//16)%16];ram=18.6<t<26.4;g=(.07 if t<12.5 else .11 if t<18.5 else .055 if ram else .13)
    if (t<12.5 or ram) and i%2:continue
    add(bell(f(d),2.4),t,.25+.5*(i%3)/2,g);
    if i%4==0:add(bell(f(d-5),3.2,.4),t,.6,g*.7)
for i in range(int((33-12.5)/(b/4))):     # kendang masuk saat jam terbuka, menguat di lorong wastra
    t=12.5+i*b/4;ram=18.6<t<26.4;g=.10 if ram else .22 if t<26 else .32
    k='D..tD.t.D.tkD.tt'[i%16]
    if k!='.':add(kendang(dict(D=72,t=190,k=260)[k],g*dict(D=1.2,t=.6,k=.4)[k]),t,.45+.1*(i%2))
for t,d,l in((6.3,7,1.5),(7.9,8,.8),(8.8,5,2.2),(27.0,10,1.2),(28.3,9,.8),(29.2,7,1.6),(30.9,8,.8),(31.8,10,1.5),(35.8,7,1.2),(37.0,5,2.6)):add(suling(f(d),l,.075),t,.4)
for t,g in((0,.3),(6,.42),(12.5,.40),(18.5,.32),(26.5,.46),(33,.55)):add(bell(f(-10),6.5,.5),t,.5,g);add(bell(f(-15),7.5,.3),t,.5,g*.8)
T=np.arange(N)/sr;kuat=np.interp(T,[0,3,12,18,19,26,27,33,40],[0,.7,1,1.1,.75,.75,1.35,1.2,.8]);add(sum(np.sin(2*np.pi*f(d)*T+p)*(.5+.5*np.sin(2*np.pi*T*r+p)) for d,p,r in((-10,0,.11),(-8,1,.07),(-7,2,.09),(-5,3,.13),(-3,4,.05),(0,5,.08)))*.028*kuat,0)
for t in(6,12.5,18.5,26.5,33):
    n=int(.7*sr);x=np.convolve(rng.normal(size=n),np.ones(24)/24,'same')*np.linspace(0,1,n)**2.5;add(x,t-.68,.5,.20)
K=int(2.8*sr);ir=rng.normal(size=(K,2))*np.exp(-np.arange(K)/sr*2.4)[:,None];ir/=np.sqrt((ir**2).sum(0));M=len(o)+K
wet=np.fft.irfft(np.fft.rfft(o,M,axis=0)*np.fft.rfft(ir,M,axis=0),M,axis=0)[:N];x=np.tanh((o[:N]+wet*.38)*1.1);x/=abs(x).max()*1.12
v=wave.open(R+'/assets-src/film/tara.wav');v=np.frombuffer(v.readframes(N),'<i2')/32767.;v=np.pad(v,(0,N-len(v)));w_=int(.25*sr);en=np.convolve((abs(v)>.01).astype(float),np.ones(w_)/w_,'same');en=np.clip(en*2,0,1);en=np.convolve(en,np.ones(w_)/w_,'same')
ru=int(.9*sr);iv=rng.normal(size=ru)*np.exp(-np.arange(ru)/sr*7);iv/=np.sqrt((iv**2).sum());vw=np.fft.irfft(np.fft.rfft(v,N+ru)*np.fft.rfft(iv,N+ru),N+ru)[:N]
x=x*(1-.62*en)[:,None]+(v*.80+vw*.10)[:,None];x[-int(1.6*sr):]*=np.linspace(1,0,int(1.6*sr))[:,None];x/=max(1,abs(x).max()*1.03)
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
