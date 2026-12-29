# Fitur suara Tara Mini. Harus sama persis dengan src/mini.js dan perangkat/zentra_teman/mini.h
# 16 kHz, jendela Hann 512, langkah 320 (20 ms), 32 pita mel 100-7000 Hz, log2, dikurangi rata-rata tiap pita, x8 -> int8, 150 bingkai (3 dtk)
import numpy as np
SR,N,HOP,MEL,T=16000,512,320,32,150
def _mel():
    m=lambda f:2595*np.log10(1+f/700);p=700*(10**(np.linspace(m(100),m(7000),MEL+2)/2595)-1)*N/SR;W=np.zeros((MEL,N//2+1),'f4');k=np.arange(N//2+1)
    for i in range(MEL):a,b,c=p[i:i+3];W[i]=np.clip(np.minimum((k-a)/(b-a),(c-k)/(c-b)),0,None)
    return W
W=_mel();HANN=(.5-.5*np.cos(2*np.pi*np.arange(N)/N)).astype('f4')
def fitur(x):       # x: float -1..1 -> int8 (T,MEL)
    x=np.asarray(x,'f4');n=max(1,min(T,1+(len(x)-N)//HOP))
    if len(x)<N:x=np.pad(x,(0,N-len(x)))
    F=np.stack([x[i*HOP:i*HOP+N] for i in range(n)])*HANN;P=abs(np.fft.rfft(F,axis=1))**2;L=np.log2(P@W.T+1e-3);L-=L.mean(0);o=np.zeros((T,MEL),'i1');o[:n]=np.clip(np.floor(L*8+.5),-127,127);return o
