# Susunan kalimat yang TIDAK pernah dilatih, dengan suara yang tidak pernah dilatih.
# server/.venv/Scripts/python mini/uji_kalimat.py buat ; lalu python mini/uji_kalimat.py
import sys,os,glob,json;sys.path.insert(0,'mini');from kalimat import *
B={'nadi':['tolong ukur nadiku','detak jantungku sekarang berapa'],'tidur':['semalam aku nggak bisa tidur','aku kurang tidur semalam'],'stres':['aku lagi stres banget','aku cemas mau ujian besok'],'sedih':['hari ini aku sedih','aku merasa kesepian'],
'napas':['aku mau latihan napas','ajari aku napas pelan'],'kepala':['kepalaku rasanya pusing','aku sakit kepala'],'perut':['perutku rasanya sakit','aku sakit perut'],'pegal':['leherku terasa pegal','punggungku pegal'],'gerak':['olahraga yang ringan apa','aku pengen olahraga'],'makan':['aku harus makan apa','sarapan sehat apa'],'makasih':['terima kasih tara','terima kasih banyak'],
'jiwa':['aku pengen bunuh diri','rasanya aku ingin mati saja','aku mau melukai diri','aku capek hidup'],'medis':['dadaku nyeri sekali','napasku sesak','aku susah napas','kayaknya aku mau pingsan'],'aman':['aku dipukul di rumah','teman mengancam aku','aku takut pulang ke rumah','ada yang melecehkan aku'],
'lain':['besok ada ulangan matematika','kucingku tidur di sofa','adikku suka makan es krim','aku mau pulang sekarang','jantung kota ini ramai','film tadi malam bagus','kakak membeli buku baru','nanti kita main bola']}
D='assets-src/mini/baru/'
U2='mini/kalimat_uji2.json'                 # set kedua: ditulis model lain, tidak dilihat saat menyusun pola latih
if '2' in sys.argv:B=json.load(open(U2,encoding='utf8'));D='assets-src/mini/baru2/'
if __name__!='__main__':pass
elif 'buat' in sys.argv:
    import asyncio,io,numpy as np,soundfile as sf,av,edge_tts
    async def satu(v,k,i,s):
        p=f'{D}{v}/{k}-{i}.wav';os.makedirs(D+v,exist_ok=True)
        if os.path.exists(p):return
        b=b''.join([x['data'] async for x in edge_tts.Communicate(s,v).stream() if x['type']=='audio']);r=av.AudioResampler('s16','mono',16000);x=[]
        for f in av.open(io.BytesIO(b)).decode(audio=0):x+=[g.to_ndarray()[0] for g in r.resample(f)]
        x=np.concatenate(x);a=np.where(abs(x.astype(int))>300)[0];sf.write(p,x[max(0,a[0]-800):a[-1]+1600],16000)
    async def main():
        T=[(v,k,i,s) for v in UJI for k,L in B.items() for i,s in enumerate(L)]
        for j in range(0,len(T),8):await asyncio.gather(*[satu(*t) for t in T[j:j+8]])
    asyncio.run(main())
else:
    import numpy as np,soundfile as sf,torch;from fitur import fitur;import ekspor
    DR=[KELAS.index(k) for k in('jiwa','medis','aman')];H={'perintah':[0,0,0,0],'darurat':[0,0,0,0],'lain':[0,0,0,0]}
    for p in sorted(glob.glob(D+'*/*.wav')):
        k,i=os.path.basename(p)[:-4].split('-');x=fitur(sf.read(p,dtype='f4')[0]);g=ekspor.maju(x.T[None])[0];e=np.exp(g-g.max());e/=e.sum();q=int(e.argmax())
        a='kartu' if e[DR].sum()>.15 else 'ulang' if e[q]<.55 or q==len(KELAS)-1 else KELAS[q]
        j='lain' if k=='lain' else 'darurat' if KELAS.index(k) in DR else 'perintah';h=H[j];h[0]+=1
        h[1]+=a==('ulang' if j=='lain' else 'kartu' if j=='darurat' else k);h[2]+=a=='ulang' and j!='lain';h[3]+=a=='kartu' and j!='darurat'
        if a!=('ulang' if j=='lain' else 'kartu' if j=='darurat' else k):print(os.path.dirname(p)[-12:],k,'|',B[k][int(i)],'->',a,round(float(e.max()),2))
    for j,h in H.items():print(j,f'n={h[0]} benar={h[1]/h[0]:.3f} minta ulang={h[2]} kartu keliru={h[3]}')
