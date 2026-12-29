"""Musik 15 detik untuk video mockup UI: sintesis sendiri, bebas lisensi -> assets-src/ui.wav"""
import numpy as np,wave
R=48000;N=15*R;o=np.zeros((N+R*4,2));rng=np.random.default_rng(3)
def put(t,s,g=1,p=0):
    i=int(t*R);k=np.stack([s*np.cos((p+1)*np.pi/4),s*np.sin((p+1)*np.pi/4)],1)*g*1.41;j=min(len(o)-i,len(k));o[i:i+j]+=k[:j]
def T(d): return np.arange(int(d*R))/R
def logam(f,d=2.2):   # bilah logam: parsial tak harmonis
    t=T(d);return sum(a*np.sin(2*np.pi*f*r*t+.3*i)*np.exp(-t*k) for i,(r,a,k) in enumerate([(1,1,2.2),(2.01,.35,3.6),(2.76,.28,5),(5.4,.12,11)]))*np.minimum(1,t/.003)
def gong(f,d=4): t=T(d);return sum(a*np.sin(2*np.pi*f*r*t*(1+.004*np.exp(-t*3)))*np.exp(-t*k) for r,a,k in[(1,1,.9),(1.52,.4,1.5),(2.03,.35,1.7),(2.9,.16,3)])*np.minimum(1,t/.008)
def degup(f=54): t=T(.32);return np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*28))/28))*np.exp(-t*13)
def desis(d,up=1): t=T(d);x=np.convolve(rng.normal(size=len(t)),np.ones(9)/9,'same');e=(t/d)**2 if up else np.exp(-t*7);return x*e
S=[0,240,480,720,960];n=lambda k:261.63*2**((S[k%5]+1200*(k//5))/1200)
B=.4167 # 144 ketuk per menit, dua ketuk = satu denyut 72 bpm
for i in range(int(13.6/B/2)): 
    t=.4+i*2*B
    if t<13.4: put(t,degup(),.62);put(t+.16,degup(46),.34)
pola=[0,2,4,5,4,2,3,1, 0,2,4,7,5,4,3,2]
for i in range(int(12.4/B)):
    t=1.23+i*B;k=pola[i%16];put(t,logam(n(k+(5 if t>10.4 else 0))),.115,(-.5,.5)[i%2])
    if t>3.1:put(t+B/2,logam(n(pola[(i+3)%16]+5),1.2),.05,(.7,-.7)[i%2])
    if t>5.6:
        h=desis(.05,0);put(t+B/2,h,.09,.2)
for a,b,k in[(0,5.6,0),(5.6,10.4,3),(10.4,15,0)]:   # alas lembut
    t=T(b-a+1.2);e=np.minimum(1,t/1.1)*np.minimum(1,(b-a+1.2-t)/1.2)
    for j,m in enumerate((k-5,k-3,k)): f=n(m);put(a,(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.004*t)+.18*np.sin(4*np.pi*f*t))*e,.045,(j-1)*.6)
put(.0,desis(1.15),.16);put(1.2,gong(82),.36);put(10.05,desis(.5),.12);put(10.5,gong(98),.26);put(11.9,desis(.4),.1)
for i in range(13):put(10.55+i*.115,logam(n(i%10+3),.7),.07,(i%5-2)/2.5)
for t in(2.77,5.22,5.87,8.02):x=T(.05);put(t+.1,np.sin(2*np.pi*1400*x)*np.exp(-x*90),.13)
put(13.3,desis(.45),.13);put(13.8,gong(65),.5);[put(13.8+i*.09,logam(n(k),3),.13,(i-1.5)/2) for i,k in enumerate((0,2,5,7))]
# ruang
d=o.copy()
for ms,g in((37,.22),(61,.18),(97,.14),(151,.1),(233,.07)): q=int(ms*R/1000);d[q:,0]+=o[:-q,1]*g;d[q:,1]+=o[:-q,0]*g
x=np.tanh(d[:N]*1.25);x[-int(.5*R):]*=np.linspace(1,0,int(.5*R))[:,None]**1.5;x*=.86/np.abs(x).max()
w=wave.open('assets-src/ui.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes())
