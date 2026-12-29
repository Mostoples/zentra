import json,csv,subprocess,sys,os,concurrent.futures as F
R=list(csv.DictReader(open('sumber/knapsack.csv',encoding='utf8')));U=sorted({r['jamu_effect'].strip() for r in R});B=[U[i:i+60] for i in range(0,len(U),60)];DS=os.path.expanduser('~/.claude/tools/ds.py');os.makedirs('klaim',exist_ok=True)
KAT='lambung,cerna,diare,sembelit,cacing,batuk,demam,kepala,pegal,sendi,kulit,luka,mulut,mata,kemih,gula,tensi,kolesterol,hati,haid,nifas,asi,tidur,bugar,nafsu,anak,infeksi,langsing,seksual,lain'
def k(i):
    o=f'klaim/{i}.json'
    if os.path.exists(o): return 1
    json.dump({str(j):x for j,x in enumerate(B[i])},open(f'klaim/in{i}.json','w',encoding='utf8'),ensure_ascii=False)
    for _ in range(3):
        subprocess.run([sys.executable,DS,f'Berkas berisi klaim produk jamu (Inggris) dengan kunci angka. Balas HANYA JSON dengan kunci yang SAMA dan LENGKAP; tiap nilai {{"u":"terjemahan Indonesia ringkas, setia, maksimal 16 kata","k":["1-3 kode paling utama"]}}. Jangan menambah klaim. Kode hanya: {KAT}.','-f',f'klaim/in{i}.json','--json','-o',o+'.t'],capture_output=True,timeout=300)
        try:
            s=open(o+'.t',encoding='utf8').read();d=json.loads(s[s.index('{'):s.rindex('}')+1]);assert set(d)=={str(j) for j in range(len(B[i]))};json.dump({B[i][int(j)]:v for j,v in d.items()},open(o,'w',encoding='utf8'),ensure_ascii=False);return 1
        except Exception: pass
    return 0
with F.ThreadPoolExecutor(12) as X: r=list(X.map(k,range(len(B))))
print(len(U),'klaim',sum(r),'/',len(B))
