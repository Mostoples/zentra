import re,urllib.request,urllib.parse,ssl,concurrent.futures as F,json,os,html
c=ssl._create_unverified_context();H={'User-Agent':'Mozilla/5.0'}
def get(u,t=60): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=t,context=c).read()
def cek(i):
    try: h=get(f'https://repository.badankebijakan.kemkes.go.id/id/eprint/{i}/').decode('utf8','replace')
    except Exception as e: return i,None,str(e)[:40]
    t=re.search('<title>([^<]*)',h,re.I);p=[x for x in sorted(set(re.findall(r'https?://[^"\s]*\.pdf',h))) if 'Thumbnail' not in x]
    if not p: p=sorted({re.sub(r'\.has\w+Version','',x) for x in re.findall(r'https?://[^"\s]*\.pdf',h)})
    return i,html.unescape(t.group(1)).strip() if t else '',p
R=list(F.ThreadPoolExecutor(16).map(cek,[*range(4700,4960),*range(5200,5405),*range(5500,5560)]))
K=[r for r in R if r[1] and re.search('ristoja|etnomedisin',r[1],re.I)];print('error',[(r[0],r[2]) for r in R if r[1] is None and '404' not in str(r[2])][:20])
def dl(r):
    i,t,p=r;o=[]
    for n,u in enumerate(p):
        f=f'p{i}_{n}.pdf'
        try:
            if not os.path.exists(f):
                b=get(u,400)
                if b[:4]!=b'%PDF': o.append((f,'bukan pdf'));continue
                open(f,'wb').write(b)
            o.append((f,os.path.getsize(f)))
        except Exception as e:o.append((f,str(e)[:50]))
    return i,t,p,o
D=list(F.ThreadPoolExecutor(6).map(dl,K));json.dump(D,open('daftar2.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for d in D:print(d[0],re.sub(r'.*(Prov|Prop|Kab)',r'\1',d[1])[:60],d[3])
