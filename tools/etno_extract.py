"""etno/raw/<id>.json -> etno/ext/<id>-<n>.json (DeepSeek) -> verifikasi kutipan -> etno/db.json"""
import json,re,sys,subprocess,pathlib,unicodedata,collections
from concurrent.futures import ThreadPoolExecutor
RAW=pathlib.Path('etno/raw');X=pathlib.Path('etno/ext');X.mkdir(exist_ok=True)
NM=dict(jawa='Jawa',bali='Bali',sunda='Sunda',batak='Batak (Toba, Karo, Mandailing, Simalungun, Pakpak, Angkola)',aceh='Aceh (termasuk Gayo, Simeulue)',papua='Papua SELAIN Dani/Lembah Baliem (Asmat, Sentani, Biak, dst.)',betawi='Betawi',dayak='Dayak',minahasa='Minahasa',bugis='Bugis (boleh Makassar bila sumber mengaitkannya, sebut di nama)',toraja='Toraja',melayu='Melayu Indonesia (Riau, Kepri, Deli, Jambi, dsb.)',dani='Dani/Hubula Lembah Baliem, termasuk kerabat Lani dan Yali bila sumber menyebut (sebut di deskripsi)')
CAT='filosofi|napas_tenang|gerak|pangan_herbal|bunyi|rehat_rawat|komunitas|wastra_ragam_hias|alam_ruang'
def brief(k):return f'''Anda kurator data budaya. Dari dokumen sumber (JSON daftar: i, title, text) ambil SEMUA unsur budaya {NM[k]} yang benar-benar dijelaskan sumber: falsafah hidup, petuah, tari, permainan, bela diri, pangan, minuman, tanaman obat, musik, alat musik, perawatan tubuh, ritus, gotong royong, kain/motif, rumah adat, tata alam. Sebanyak dan serinci mungkin, satu unsur satu entri, tanpa duplikat.
Keluarkan HANYA JSON: {{"entries":[{{"n":"nama","c":"salah satu: {CAT}","d":"deskripsi 1-3 kalimat bahasa Indonesia, spesifik, hanya fakta dari sumber","f":"makna/filosofi/nilai menurut SUMBER, 1-2 kalimat; string kosong bila sumber tidak menyebutnya","en":"deskripsi singkat bahasa Inggris 1 kalimat","q":"kutipan PERSIS sama huruf demi huruf dari text sumber, 60-240 karakter, tanpa elipsis, yang mendukung d atau f","s":nomor i sumber,"w":"catatan kehati-hatian bila perlu: sakral, alkohol, tembakau, satwa dilindungi, risiko kesehatan; atau kosong"}}]}}
Aturan: jangan menambah pengetahuan sendiri; jangan mengklaim khasiat, tulis "secara tradisional dipakai untuk ..."; lewati unsur milik budaya lain, tokoh politik, dan data administrasi; bahasa ringkas dan hormat.'''
def norm(s):return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip()
def jobs(k):
    D=json.loads((RAW/f'{k}.json').read_text(encoding='utf8'));D.sort(key=lambda d:-(d.get('pri',2)*100+min(d.get('hits',5),60)));B=[];cur=[];n=0
    for i,d in enumerate(D):
        t=d['text'][:14000 if d.get('pri',0)==3 else 7000]
        if n+len(t)>27000 and cur:B.append(cur);cur=[];n=0
        cur.append(dict(i=i,title=d['title'],text=t));n+=len(t)
    if cur:B.append(cur)
    return D,B[:16]
def work(a):
    k,j,b=a;o=X/f'{k}-{j}.json'
    if o.exists():return
    f=X/f'_{k}-{j}.in.json';f.write_text(json.dumps(b,ensure_ascii=False),encoding='utf8')
    for _ in range(2):
        r=subprocess.run([sys.executable,str(pathlib.Path.home()/'.claude/tools/ds.py'),brief(k),'-f',str(f),'--json','--max','24000','-o',str(o)],capture_output=True,text=True,encoding='utf8',errors='replace')
        try:json.loads(o.read_text(encoding='utf8'));f.unlink();return
        except Exception as e:err=(r.stderr or r.stdout)[-200:];o.unlink(missing_ok=True)
    print('GAGAL',k,j,err,flush=True)
def build():
    db=[];st={}
    for k in NM:
        if not (RAW/f'{k}.json').exists():continue
        D,_=jobs(k);seen={};bad=0
        for p in sorted(X.glob(f'{k}-*.json'),key=lambda p:int(p.stem.split('-')[1])):
            try:E=json.loads(p.read_text(encoding='utf8'))['entries']
            except Exception:continue
            for e in E:
                try:
                    s=D[int(e['s'])];q=norm(e['q'])
                    if len(q)<35 or q not in norm(s['text']) or e['c'] not in CAT.split('|'):bad+=1;continue
                except Exception:bad+=1;continue
                key=re.sub(r'\b(tari|suku|alat musik|tradisi|upacara|permainan|kain|rumah|adat|batak|toraja|bali|jawa|aceh|betawi)\b','',norm(re.sub(r'\(.*?\)','',e['n']))).strip() or norm(e['n']);src=dict(t=s['title'],u=s['url'],k=s['kind'])
                r=dict(b=k,n=e['n'].strip(),c=e['c'],d=e['d'].strip(),f=e.get('f','').strip(),en=e.get('en','').strip(),w=e.get('w','').strip(),q=e['q'].strip(),src=[src])
                if key in seen:
                    o=seen[key]
                    if src['u'] not in [z['u'] for z in o['src']]:o['src'].append(src)
                    if len(r['d'])+2*len(r['f'])>len(o['d'])+2*len(o['f']):
                        for z in('d','f','en','q','c','n'):o[z]=r[z]
                    o['w']=o['w'] or r['w']
                else:seen[key]=r
        db+=seen.values();c=collections.Counter(e['c'] for e in seen.values());st[k]=(len(seen),bad,sum(bool(e['f']) for e in seen.values()),dict(c))
    pathlib.Path('etno/db.json').write_text(json.dumps(db,ensure_ascii=False,indent=0),encoding='utf8')
    pathlib.Path('etno/bad.json').write_text(json.dumps({k:v[1] for k,v in st.items()}))
    for k,v in st.items():print(k,'entri',v[0],'ditolak',v[1],'berfilosofi',v[2],v[3])
    print('TOTAL',len(db),'sumber unik',len({s['u'] for e in db for s in e['src']}))
if __name__=='__main__' and sys.argv[1:]==['build']:build();sys.exit()
if __name__=='__main__':
    ks=[a for a in sys.argv[1:] if a in NM] or [k for k in NM if (RAW/f'{k}.json').exists()]
    A=[(k,j,b) for k in ks for j,b in enumerate(jobs(k)[1])];print(len(A),'bagian',flush=True)
    with ThreadPoolExecutor(10) as ex:list(ex.map(work,A))
    build()
