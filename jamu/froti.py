import re,json
t=open('sumber/froti.txt',encoding='utf8').read();hal=[(m.start(),int(m.group(1))) for m in re.finditer(r'(?m)^\s*-(\d+)-\s*$',t)]
H=lambda p:max([h for s,h in hal if s<=p] or [0])
B=r'(?m)^\s*\d+\.\s*\n?\s*(?:\d+\.\s*)?Ramuan\s+(?:untuk\s+)?([^\n]+)\n';J=[(m.start(),m.end(),re.sub(r'\s+',' ',m.group(1)).strip()) for m in re.finditer(r'(?m)^[ ]*\d+\.\s*Ramuan\s+(?:untuk\s+)?([^\n]+)\n',t) if m.start()>10500]
O=[];FL={'Bagian yang digunakan':'bagian','Manfaat':'manfaat','Larangan':'larangan','Peringatan':'peringatan','Efek samping':'efek','Interaksi':'interaksi','Dosis':'dosis','Cara pembuatan/penggunaan':'cara'}
for i,(s,e,n) in enumerate(J):
    b=t[e:J[i+1][0] if i+1<len(J) else len(t)]
    for m in re.finditer(r'(?m)^\s*(?:[a-z]\.\s*\n?)?\s*([A-Z][^\n]{2,60})\n\s*([A-Z][^\n]{3,90})\n(?:[^\n]*\n){0,3}?\s*Gambar[^\n]*\n',b):
        nx=re.search(r'(?m)^\s*Gambar ',b[m.end():]);k=b[m.end():m.end()+nx.start() if nx else len(b)]
        r={'untuk':n,'nama':m.group(1).strip(),'latin':m.group(2).strip(),'hal':H(e+m.start())}
        for a,z in FL.items():
            q=re.search(r'\d+\)\s*'+(r'Cara\s+(?:pembuatan|penggunaan|pemakaian|pengolahan)[^:\n]*(?:\n[^:\n]{0,40})?' if z=='cara' else re.escape(a))+r'\s*:?(.*?)(?=\n\s*\d+\)\s|\Z)',k,re.S);r[z]=re.sub(r'\s+',' ',re.sub(r'\n\s*-\d+-\s*\n',' ',q.group(1))).strip() if q else ''
        r.update({k:re.sub(r'\s*-\d+-\s*$','',v) for k,v in r.items() if isinstance(v,str)});'Tumbuhan Pekarangan' in r['nama'] or O.append(r)
json.dump(O,open('froti.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(J),'judul',len(O),'ramuan');0 and print([x[2] for x in J]);print('kosong',[(r['nama'],[k for k in r if not r[k]]) for r in O if not all(r.values())]);0 and print([(r['nama'],r['latin'],r['hal']) for r in O]);0 and print(json.dumps(O[3],ensure_ascii=False));print(t.count('Gambar '))
