# Saring: kutipan harus ditemukan di teks sumber, tanpa ganda.
import json,glob,re,collections
N=lambda s:re.sub(r'[\W_\d]+','',s.lower());C=collections.Counter();O=[];seen=set()
for f in sorted(glob.glob('hasil/*.json')):
    kd=re.match(r'hasil.(\w+)_',f).group(1);t=N(open(f.replace('hasil','potong').replace('.json','.txt'),encoding='utf8').read())
    for r in json.load(open(f,encoding='utf8'))['r']:
        C[kd,'semua']+=1
        try: q=N(r['q']);b=[{k:str(x.get(k) or '').strip() for k in 'ldp'} for x in r['b']]
        except Exception: C[kd,'cacat']+=1;continue
        if len(q)<18 or q not in t: C[kd,'kutipan tak cocok']+=1;continue
        k=(kd,q,b[0]['l'] or b[0]['d'] if b else '')
        if k in seen: C[kd,'ganda']+=1;continue
        seen.add(k)
        if not b: C[kd,'tanpa bahan']+=1;continue
        O.append({**r,'b':b,'s':kd});C[kd,'lolos']+=1
json.dump(O,open('lolos.json','w',encoding='utf8'),ensure_ascii=False)
for k,v in sorted(C.items()):print(*k,v)
print(len(O));L=collections.Counter(re.sub(r'\W+',' ',x['l']).strip() for r in O for x in r['b'][:1]);print(len(L),L.most_common(25))
print(collections.Counter(k for r in O for k in r['k']).most_common());print('multi',sum(len(r['b'])>1 for r in O))
