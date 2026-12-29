# Ekstraksi catatan ramuan dari buku. Tiap catatan wajib punya kutipan asli yang ditemukan mesin di teks sumber.
import re,json,os,sys,subprocess,concurrent.futures as F
DS=os.path.expanduser('~/.claude/tools/ds.py')
BUKU={'heyne1':'denuttigeplanten01heyn','heyne2':'denuttigeplanten02heyn','heyne3':'denuttigeplanten03heyn','heyne4':'denuttigeplanten04heyn','hasskarl':'aanteekeningenov1845hass','waitz':'b22389945','melayu':'biostor-248428','kampung':'biostor-248484'}
KAT='lambung,cerna,diare,sembelit,cacing,batuk,demam,kepala,pegal,sendi,kulit,luka,mulut,mata,kemih,gula,tensi,hati,haid,nifas,asi,tidur,bugar,nafsu,anak,infeksi,racun,lain'
INS=f'''Teks terlampir adalah hasil pindai (OCR) buku lama tentang tumbuhan dan pengobatan di Nusantara/Melayu (bahasa Belanda, Jerman, atau Inggris).
Ambil SETIAP pemakaian obat/kesehatan tradisional yang disebut teks. Satu ramuan atau satu pemakaian = satu objek. Jangan menggabung pemakaian berbeda, jangan mengarang, jangan menambah pengetahuan dari luar teks. Lewati pemakaian bukan obat (kayu, makanan biasa, tali, pewarna).
Balas HANYA JSON: {{"r":[{{"b":[{{"l":"nama Latin seperti di teks atau \\"\\"","d":"nama lokal seperti di teks atau \\"\\"","p":"bagian dalam bahasa Indonesia (daun/akar/kulit batang/rimpang/buah/biji/getah/bunga/herba/...)"}}],"u":"kegunaan menurut teks, bahasa Indonesia, maksimal 14 kata","k":["1-3 kode"],"c":"cara menyiapkan dan memakai menurut teks, bahasa Indonesia, maksimal 22 kata, tanpa angka dosis; \\"\\" bila tidak disebut","j":"minum/oles/kumur/hirup/mandi/tetes/kunyah/tempel/lain","w":"daerah atau suku bila disebut, kalau tidak \\"\\"","q":"kutipan PERSIS dari teks, 6-16 kata berurutan, bahasa asli, yang memuat kegunaan itu"}}]}}
b memuat SEMUA bahan ramuan itu (tumbuhan utama lebih dulu; bahan non-tumbuhan seperti madu, garam, telur juga, l kosong). Judul spesies berlaku untuk paragraf sesudahnya.
Kode k hanya dari: {KAT}. Kalau tidak ada pemakaian obat, balas {{"r":[]}}.'''
def potong(t,n=8000,ov=900):
    P=re.split(r'\n\s*\n',t);o=[];b='';
    for p in P:
        if len(b)+len(p)>n and b: o.append(b);b=b[-ov:]
        b+='\n\n'+p
    return o+[b]
MED=re.compile(r'genees|koorts|ziekt|tegen\b|buik|pijn|wond|hoest|zweer|zwelling|afkooksel|aftreksel|aambei|diarr|urine|purge|braak|worm|huid|hoofd|bloed|fever|medicin|decoction|poultice|child|Krank|Fieber|Mittel',re.I)
def kerja(a):
    kd,i,t=a;f=f'potong/{kd}_{i:04}.txt';o=f'hasil/{kd}_{i:04}.json'
    if os.path.exists(o): return 'ada'
    open(f,'w',encoding='utf8').write(t)
    for _ in range(3):
        try: subprocess.run([sys.executable,DS,INS,'-f',f,'--json','-o',o+'.tmp'],capture_output=True,timeout=400)
        except subprocess.TimeoutExpired: continue
        try:
            s=open(o+'.tmp',encoding='utf8').read();s=s[s.index('{'):s.rindex('}')+1];d=json.loads(s);assert isinstance(d['r'],list)
            json.dump(d,open(o,'w',encoding='utf8'),ensure_ascii=False);os.remove(o+'.tmp');return 'ok'
        except Exception: pass
    return 'gagal '+o
if __name__=='__main__':
    T=[]
    for kd,s in BUKU.items():
        t=re.sub(r'[ \t]+',' ',open(f'sumber/{s}.txt',encoding='utf8',errors='replace').read())
        T+=[(kd,i,x) for i,x in enumerate(potong(t)) if len(MED.findall(x))>=3]
    if len(sys.argv)>1: T=[x for x in T if x[0]==sys.argv[1]][int(sys.argv[2]):int(sys.argv[3])]
    print(len(T),'potong',flush=True);n=0
    with F.ThreadPoolExecutor(20) as X:
        for r in X.map(kerja,T):
            n+=1
            if r.startswith('gagal') or n%50==0: print(n,r,flush=True)
