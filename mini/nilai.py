# Nilai model 8 bit pada suara yang tidak pernah dipakai melatih: python mini/nilai.py [yakin] [darurat]
# Aturan sama dengan src/teman.js dan zentra_teman.ino: jumlah peluang jiwa+medis+aman dulu, baru maksud teratas.
import sys,json,numpy as np
sys.path.insert(0,'mini');from kalimat import *
Y=float(sys.argv[1]) if len(sys.argv)>1 else .55;Dr=float(sys.argv[2]) if len(sys.argv)>2 else .15
z=np.load('assets-src/mini/uji.npz');y,p=z['y'],z['p'];g=np.load('assets-src/mini/uji_g.npy');e=np.exp(g-g.max(1,keepdims=True));P=e/e.sum(1,keepdims=True)
DR=[KELAS.index(k) for k in('jiwa','medis','aman')];n=len(KELAS)-1;d=P[:,DR].sum(1);q=P.argmax(1)
a=np.where(d>Dr,DR[0]+100,np.where((P.max(1)>=Y)&(q!=n)&~np.isin(q,DR),q,-1))      # 100+ = kartu bantuan, -1 = minta ulang
gd=np.isin(y,DR);pr=(y<n)&~gd;src=np.array(['fleurs' if 'fleurs' in s else 'bising' if s=='bising' else 'mirip' for s in p]);H={}
H['perintah']=dict(n=int(pr.sum()),benar=float((a==y)[pr].mean()),minta_ulang=float((a==-1)[pr].mean()),salah=float(((a!=y)&(a!=-1))[pr].mean()),jadi_kartu=float((a>=100)[pr].mean()))
H['darurat']=dict(n=int(gd.sum()),kartu=float((a>=100)[gd].mean()),minta_ulang=float((a==-1)[gd].mean()),topik_lain=float(((a>=0)&(a<100))[gd].mean()))
for s in('mirip','fleurs','bising'):m=(y==n)&(src==s);H['bukan perintah: '+s]=dict(n=int(m.sum()),diam=float((a==-1)[m].mean()),salah_jawab=float(((a>=0)&(a<100))[m].mean()),kartu=float((a>=100)[m].mean()))
for k,v in H.items():print(k,{i:round(j,3) for i,j in v.items()})
print('per kelas',{k:round(float((a==i)[y==i].mean() if i not in DR else (a>=100)[y==i].mean()),2) for i,k in enumerate(KELAS[:n])})
for v in UJI:m=np.array([v in s for s in p]);print(v,'perintah',round(float((a==y)[m&pr].mean()),3),'darurat',round(float((a>=100)[m&gd].mean()),3))
for t in(.1,.15,.2,.3,.4,.5):print('ambang darurat',t,'tertangkap',round(float((d>t)[gd].mean()),3),'salah kartu perintah',round(float((d>t)[pr].mean()),3),'salah kartu lain',round(float((d>t)[y==n].mean()),3))
json.dump(H,open('assets-src/mini/nilai.json','w'),indent=1)
