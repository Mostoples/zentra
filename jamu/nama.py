# Samakan nama latin lama ke nama diterima GBIF
import json,re,csv,urllib.request,urllib.parse,concurrent.futures as F,os,collections
def bersih(l):
    l=re.sub(r'\([^)]*\)|\?|\*|\bvar\..*',' ',l);w=re.findall(r"[A-Za-z][A-Za-z\-]+",l)
    if not w: return ''
    g=w[0].capitalize();s=w[1].lower() if len(w)>1 and len(w[1])>3 and not re.match(r'(Linn|Bl|Lam|sp|spp|spec|and|et|en|of|or|ex)$',w[1],re.I) else ''
    return (g+' '+s).strip()
PRODUK=[r for r in csv.DictReader(open('sumber/knapsack.csv',encoding='utf8'))]
ORG='Rhizoma|Fructus|Folium|Cortex|Herba|Semen|Radix|Oleum|Lignum|Flos|Bulbus|Caulis|Pericarpium|Tuber|Resina|Gummi|Extractum'
if __name__=='__main__':
    S={bersih(x['l']) for r in json.load(open('lolos.json',encoding='utf8')) for x in r['b']}|{bersih(r['latin']) for r in json.load(open('froti.json',encoding='utf8'))}|{bersih(re.sub(ORG,'',x)) for r in PRODUK for x in r['bahan jamu'].split(',')};S.discard('')
    P='gbif.json';G=json.load(open(P,encoding='utf8')) if os.path.exists(P) else {}
    def m(n):
        for _ in range(3):
            try:
                d=json.load(urllib.request.urlopen('https://api.gbif.org/v1/species/match?'+urllib.parse.urlencode({'name':n,'kingdom':'Plantae'}),timeout=30))
                return n,{'t':d.get('matchType'),'a':d.get('species') if d.get('rank') in('SPECIES','SUBSPECIES','VARIETY') else d.get('genus'),'r':d.get('rank'),'f':d.get('family'),'c':d.get('confidence'),'n':d.get('canonicalName')}
            except Exception: pass
        return n,None
    with F.ThreadPoolExecutor(16) as X:
        for n,v in X.map(m,[s for s in S if not G.get(s)]): G[n]=v
    json.dump(G,open(P,'w',encoding='utf8'),ensure_ascii=False,indent=0)
    print(len(S),collections.Counter((v or {}).get('t') for v in G.values()),len({v['a'] for v in G.values() if v and v['a']}))
    print([(k,v['n'],v['c']) for k,v in G.items() if v and v['t']=='FUZZY'][:40])
