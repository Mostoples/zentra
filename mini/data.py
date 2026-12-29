# Perkaya data: python mini/data.py -> assets-src/mini/{latih,uji}.npz (paralel, CPU)
import os;os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import sys,glob,numpy as np,soundfile as sf
sys.path.insert(0,'mini');from kalimat import *;from fitur import *
from concurrent.futures import ProcessPoolExecutor
from scipy.signal import fftconvolve
D='assets-src/mini/'
def ubah(x,r):       # kecepatan + nada
    n=int(len(x)/r);return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x).astype('f4')
def warna(x,g):      # respons mikrofon acak + dengung
    F=np.fft.rfft(x);f=np.linspace(0,1,len(F));k=g.uniform(-9,9,6);F*=10**(np.interp(f,np.linspace(0,1,6),k)/20);
    if g.random()<.5:F*=1/(1+(g.uniform(.004,.03)/(f+1e-4))**2)
    if g.random()<.3:F*=1/(1+(f/g.uniform(.4,.9))**6)
    return np.fft.irfft(F,len(x)).astype('f4')
def gema(x,g):
    n=int(16000*g.uniform(.04,.35));h=g.normal(size=n)*np.exp(-np.arange(n)/n*6)*g.uniform(.02,.14);h[0]=1;return fftconvolve(x,h)[:len(x)+n//2].astype('f4')
def derau(n,g,lt):
    c=g.random()
    if c<.45 and lt:p=sf.read(lt[g.integers(len(lt))],dtype='f4')[0];i=g.integers(max(1,len(p)-n));z=np.resize(p[i:i+n],n)
    else:z=g.normal(size=n);F=np.fft.rfft(z);F/=np.maximum(1,np.arange(len(F)))**g.uniform(0,1);z=np.fft.irfft(F,n)
    return (z/(np.sqrt((z**2).mean())+1e-9)).astype('f4')
def potong(x,g,L=2.98):
    n=int(L*16000);a=int(g.uniform(0,.35)*16000);b=int(g.uniform(.1,.6)*16000);x=np.concatenate([np.zeros(a,'f4'),x,np.zeros(b,'f4')]);return x[:n]
def olah(a):
    p,y,n,sd,lt,keras=a;g=np.random.default_rng(sd);o=[]
    x0=sf.read(p,dtype='f4')[0] if p else None
    for i in range(n):
        x=x0
        if x is None:      # bising saja: desis, ketukan, dengung
            m=int(16000*g.uniform(.4,2.6));x=derau(m,g,lt if g.random()<.3 else [])*g.uniform(.05,1)
            if g.random()<.6:
                e=np.zeros(m,'f4');
                for q in g.integers(0,m,g.integers(1,7)):e[q:]+=np.exp(-np.arange(m-q)/g.uniform(200,4000))
                x=x*e
            if g.random()<.3:x=x+np.sin(2*np.pi*g.uniform(80,3000)*np.arange(m)/16000)*g.uniform(0,2)
            x=x.astype('f4')
        if y==len(KELAS)-1 and len(x)>50000:m=int(g.uniform(.5,2.6)*16000);j=g.integers(len(x)-m);x=x[j:j+m]
        if keras:x=ubah(x,g.uniform(.80,1.28))
        if keras and g.random()<.6:x=gema(x,g)
        x=x/(abs(x).max()+1e-6);x=potong(x,g)
        if keras:x=warna(x,g)
        s=g.uniform(4,30) if keras else 20
        x=x+derau(len(x),g,lt)*np.sqrt((x**2).mean())*10**(-s/20);x=x/(abs(x).max()+1e-6)*10**(g.uniform(-28,-3)/20);o.append(fitur(np.round(x*32767)/32768))
    return np.stack(o),[y]*n,[p or 'bising']*n
def main():
    fl={s:sorted(glob.glob(f'{D}fleurs/{s}/*.wav')) for s in('dev','test')};L,U=[],[];sd=0
    for v in sorted(os.listdir(D+'wav')):
        for p in glob.glob(f'{D}wav/{v}/*.wav'):
            y=KELAS.index(os.path.basename(p).split('-')[0]);sd+=1
            (U if v in UJI else L).append((p,y,1 if v in UJI else 8,sd,fl['test' if v in UJI else 'dev'],v not in UJI))
            if v in UJI:U.append((p,y,1,sd+10**6,fl['test'],True))
    for p in sorted(glob.glob(D+'wav2/*/*.wav')):sd+=1;L.append((p,KELAS.index(os.path.basename(p).split('-')[0]),9,sd,fl['dev'],True))      # kalimat pola
    L+=[(p,len(KELAS)-1,30,sd+i,fl['dev'],True) for i,p in enumerate(fl['dev'])];U+=[(p,len(KELAS)-1,4,sd+10**5+i,fl['test'],True) for i,p in enumerate(fl['test'])]
    L+=[(None,len(KELAS)-1,40,sd+2*10**5+i,fl['dev'],True) for i in range(60)];U+=[(None,len(KELAS)-1,10,sd+3*10**5+i,fl['test'],True) for i in range(30)]
    for n,A in(('latih',L),('uji',U)):
        with ProcessPoolExecutor(10) as ex:R=list(ex.map(olah,A,chunksize=8))
        X=np.concatenate([r[0] for r in R]);y=np.concatenate([r[1] for r in R]);np.savez(f'{D}{n}.npz',X=X,y=y,p=np.concatenate([r[2] for r in R]));print(n,X.shape)
if __name__=='__main__':main()
