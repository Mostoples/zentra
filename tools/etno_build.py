"""etno/db.json + etno/laku.py -> src/laku.js, public/data/*.json, etno/stats.json; memeriksa rujukan laku"""
import json,pathlib,re,sys,collections
sys.path.insert(0,'etno');from laku import L
db=json.load(open('etno/db.json',encoding='utf8'));ids='jawa bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani'.split()
src=open('src/motif.js',encoding='utf8').read();M={a:(b,c) for a,b,c in re.findall(r"id: '(\w+)', n: '([^']+)', m: '([^']+)'",src)}
EN=dict(jawa='Javanese',bali='Balinese',sunda='Sundanese',batak='Batak',aceh='Acehnese',papua='Papuan',betawi='Betawi',dayak='Dayak',minahasa='Minahasan',bugis='Buginese',toraja='Torajan',melayu='Malay',dani='Dani')
per=[];O=pathlib.Path('public/data');O.mkdir(exist_ok=True);tot=0
for i in ids:
    E=[e for e in db if e['b']==i]
    if not E:continue
    tot+=len(E);E.sort(key=lambda e:(not e['f'],-len(e['src']),-len(e['d'])));per.append(dict(id=i,id_=M[i][0],en=EN[i],m=M[i][1],n=len(E),f=sum(bool(e['f']) for e in E)))
    (O/f'{i}.json').write_text(json.dumps([dict(n=e['n'],c=e['c'],d=e['d'],f=e['f'],w=e['w'],q=e['q'],s=[[s['t'],s['u']] for s in e['src'][:4]]) for e in E],ensure_ascii=False,separators=(',',':')),encoding='utf8')
bad=json.load(open('etno/bad.json')) if pathlib.Path('etno/bad.json').exists() else {}
a=max(per,key=lambda e:e['n']);b=min(per,key=lambda e:e['n'])
pend=[dict(en=EN[i],m=M[i][1]) for i in ids if not any(e['b']==i for e in db)]
json.dump(dict(pend=pend,total=tot,src=len({s['u'] for e in db for s in e['src']}),fil=sum(e['f'] for e in per),bad=sum(bad.values()),maxn=a['en']+' culture',minn=b['en']+' culture',per=per),open('etno/stats.json','w',encoding='utf8'),ensure_ascii=False)
json.dump(dict(total=tot,per={e['id']:e['n'] for e in per}),open(O/'index.json','w'))
N={i:{e['n'] for e in db if e['b']==i} for i in ids}
for i in L:
    for k in L[i]['k']:
        if k and k not in N[i]:print('RUJUKAN TIDAK ADA',i,k)
g=lambda i:L.get(i) or L['jawa']
js=lambda x:json.dumps(x,ensure_ascii=False)
open('src/laku.js','w',encoding='utf8').write('// dibuat oleh tools/etno_build.py dari etno/laku.py\nexport const PETUAH = '+js({i:dict(t=g(i)['t'],a=g(i)['a']) for i in ids})+';\nexport const MAKNA = '+js({i:g(i)['m'] for i in ids})+';\nexport const L5 = '+js({i:[dict(n=n,s=s,d=d,f=f,h=h) for n,s,d,f,h in g(i)['l']] for i in ids})+';\n')
print('total',tot,'budaya',len(per),'laku',len(L))
