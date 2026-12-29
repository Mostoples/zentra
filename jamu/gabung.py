# Gabungkan jadi public/data/jamu.json
import json,re,csv,collections,glob,sys
from nama import bersih,ORG,PRODUK
G=json.load(open('gbif.json',encoding='utf8'));C=collections.Counter
GEN={'Andrographidis':'Andrographis','Aucklandiae':'Aucklandia','Ligustici':'Ligusticum','Arcangelisae':'Arcangelisia','Languas':'Alpinia'}
TETAP={'Hibiscus rosa':'Hibiscus rosa-sinensis','Hibiscus rosasinensis':'Hibiscus rosa-sinensis','Curcuma domestica':'Curcuma longa','Piper betel':'Piper betle','Zingiber aromaticum':'Zingiber zerumbet','Zingiber purpureum':'Zingiber montanum','Zingiber cassumunar':'Zingiber montanum','Curcuma xanthorriza':'Curcuma zanthorrhiza','Curcuma xanthorrhiza':'Curcuma zanthorrhiza','Curcuma xanthorhiza':'Curcuma zanthorrhiza','Strobillanthus crispus':'Strobilanthes crispa','Strobilanthes crispus':'Strobilanthes crispa','Orthosiphon stamineus':'Orthosiphon aristatus','Orthosiphon spicatus':'Orthosiphon aristatus','Coleus scutellariodes':'Coleus scutellarioides','Ocimum canum':'Ocimum americanum','Cyclea barbata':'Cyclea barbata','Parkia roxburghii':'Parkia timoriana','Tinospora cripa':'Tinospora crispa','Zingiberofficinalerosc':'Zingiber officinale','Eugenia aromatica':'Syzygium aromaticum','Eugenia polyantha':'Syzygium polyanthum','Hydrocotyle asiatica':'Centella asiatica','Capsicum annum':'Capsicum annuum','Eclipta alba':'Eclipta prostrata','Piperis albi':'Piper nigrum','Atractylodis macrocephala':'Atractylodes macrocephala','Melaleuca leucadendron':'Melaleuca leucadendra','Eugenia caryophyllata':'Syzygium aromaticum','Euphorbia pilulifera':'Euphorbia hirta','Ligusticum wallichi':'Ligusticum wallichii'}
def sp(l):
    n=bersih(l); 
    if not n: return ''
    w=n.split(' ');w[0]=GEN.get(w[0],w[0]);n=' '.join(w)
    if n in TETAP: return TETAP[n]
    g=G.get(bersih(l))
    if n!=bersih(l) and not (g and g['t']=='EXACT'): return n
    if g and g['a'] and (g['t']=='EXACT' or g['t']=='FUZZY' and g['c']>=93): return TETAP.get(g['a'],g['a'])
    return n
def eja(d):
    d=re.sub(r'[âàáä]','a',re.sub(r'[êèéë]','e',re.sub(r'[ôòóö]','o',re.sub(r'[îìíï]','i',re.sub(r'[ûùúü]','u',d)))));m=lambda s:s
    for a,b in [('oe','u'),('Oe','U'),('tj','c'),('Tj','C'),('dj','\1'),('Dj','\2'),('nj','ny'),('Nj','Ny'),('sj','sy'),('ch(?=[aeiou])','c'),('j','y'),('J','Y'),('\1','j'),('\2','J')]: d=re.sub(a,b,d)
    return d
KODE='lambung cerna diare sembelit cacing batuk demam kepala pegal sendi kulit luka mulut mata kemih gula tensi kolesterol hati haid nifas asi tidur bugar nafsu anak infeksi langsing lain'.split()
# tidak ditampilkan: pengguguran, pencegah hamil, seksual, narkotika, racun untuk membunuh, hewan, sihir
TOLAK=re.compile(r'gugur|abort|afdrijv|vruchtafdr|miscarr|mencegah (ke)?hamil|kontrasep|steril|mandul|afrodis|aphrodis|syahwat|birahi|gairah|seksual|sexual|virility|kejantanan|vitalitas pria|ereksi|sperma|ejakulasi|impoten|payudara|breast|veneris|venere|sifilis|syphil|gonor|kencing nanah|kelamin|vagina|keperawanan|rapet|opium|candu|ganja|cannabis|memabuk|bedwelm|membunuh|racun ikan|meracuni|menangkap ikan|panah|pijlgif|dooden|sihir|roh|hantu|setan|kesurupan|jimat|guna-guna|penangkal|spirit|devil|charm|kuda|kerbau|sapi|ternak|hewan|ayam aduan|unggas|anjing|cattle|horse|buffalo|poultry|elephant|gajah|urine|kencing (kuda|manusia)|tinja|kotoran',re.I)
BERAT=re.compile(r'kanker|tumor|kolera|cholera|kusta|lepra|tbc|tuberkul|tering|malaria|tetanus|rabies|tifus|typh|cacar|difteri|disentri|dysenter|beri-beri|ular|kejang|stuip|ayan|epilep|lumpuh|stroke|jantung|batuk darah|muntah darah|nifas.*demam|puerperal|beracun|keracunan|sesak|asma|kuning|jaundice|ginjal|batu empedu|diabet|kencing manis|darah tinggi|hipertens',re.I)
RACUN={g for g in 'Jatropha Datura Brugmansia Abrus Strychnos Nerium Croton Cerbera Aconitum Gloriosa Antiaris Derris Anamirta Euphorbia Papaver Cannabis Excoecaria Semecarpus Calotropis Plumbago Aristolochia Ricinus Cascabela Thevetia Pangium Alocasia Dieffenbachia Melia Rauvolfia Digitalis Atropa Crinum Hippobroma Lantana Holarrhena Gluta Barringtonia Dioscorea Amorphophallus Homalomena Typhonium Colchicum Cinchona Argemone Hura Lobelia Pachyrhizus Milletia Millettia Tabernaemontana Alstonia Symphytum Gelsemium Anemone Clematis Areca Nicotiana Hyoscyamus Ephedra Brucea Heliotropium Crotalaria Cycas Excoecaria Sapium Triadica Buxus Pittosporum'.split()}
SRC=[('froti','Formularium Ramuan Obat Tradisional Indonesia','Kementerian Kesehatan RI, HK.01.07/MENKES/187/2017',2017,'https://sumutprov.go.id/content/userfiles/Pengumuman/KMK_No._HK_.01_.07-MENKES-187-2017_ttg_Formularium_Ramuan_Obat_Tradisional_Indonesia.PDF'),
('produk','KNApSAcK Jamu','Jamu terdaftar di BPOM saat data dihimpun, NAIST dan IPB',2012,'http://www.knapsackfamily.com/jamu/top.php'),
('heyne','De nuttige planten van Nederlandsch-Indië','K. Heyne, empat jilid','1913–1917','https://archive.org/details/denuttigeplanten01heyn'),
('hasskarl','Aanteekeningen over het nut, door de bewoners van Java aan eenige planten toegeschreven','J. K. Hasskarl',1845,'https://archive.org/details/aanteekeningenov1845hass'),
('waitz','Praktische Beobachtungen über einige javanische Arzneimittel','F. A. C. Waitz',1829,'https://archive.org/details/b22389945'),
('melayu','The Medical Book of Malayan Medicine','terjemahan Inche’ Ismail, disunting J. D. Gimlette dan I. H. Burkill',1930,'https://archive.org/details/biostor-248428'),
('kampung','Malay Village Medicine','I. H. Burkill dan Mohamad Haniff',1930,'https://archive.org/details/biostor-248484')]
ID={'heyne1':'denuttigeplanten01heyn','heyne2':'denuttigeplanten02heyn','heyne3':'denuttigeplanten03heyn','heyne4':'denuttigeplanten04heyn','hasskarl':'aanteekeningenov1845hass','waitz':'b22389945','melayu':'biostor-248428','kampung':'biostor-248484'}
FK=[('Kepala','kepala'),('Demam','demam'),('Selesma','batuk'),('Mimisan','lain'),('Bau Mulut','mulut'),('Gigi','mulut'),('Gondong','lain'),('Panas Dalam','mulut'),('Tenggorok','batuk'),('Batuk','batuk'),('Leher','pegal'),('Terkilir','pegal'),('Encok','sendi'),('Pinggang','pegal'),('Susu','asi'),('Haid','haid'),('Nifas','nifas'),('Kurang Darah','bugar'),('Letih','bugar'),('Nafsu','nafsu'),('Kembung','lambung'),('Masuk Angin','lambung'),('Mual','lambung'),('Mulas','cerna'),('Wasir','cerna'),('Cacing','cacing'),('Mencret','diare'),('Pelangsing','langsing'),('Air Seni','kemih'),('Kencing Batu','kemih'),('Kencing Manis','gula'),('Lemak','kolesterol'),('Batu Empedu','hati'),('Luka Bakar','luka')]
if __name__=='__main__':
    IND=json.load(open('indo.json',encoding='utf8')) if glob.glob('indo.json') else {}
    S=[];SI={};R=[];buang=C()
    def si(n):
        if n not in SI: SI[n]=len(S);S.append(n)
        return SI[n]
    def bahan(l,d,p): n=sp(l);return [si(n) if n else -1,(d or '').strip()[:40],(p or '').strip()[:18]]
    for r in json.load(open('froti.json',encoding='utf8')):
        if 'Syahwat' in r['untuk']: buang['seksual']+=1;continue
        k=next((v for a,v in FK if a in r['untuk']),'kulit');u=re.sub(r'^Untuk\s+','',r['untuk']).strip();u=re.sub(r'\s*/\s*',' atau ',u).replace('Pelancar Air Susu Ibu (ASI)','Pelancar ASI').replace(' (Dysmenorrhoea)','').replace('Tujuh Keliling','berputar').lower().replace('asi','ASI') if 'ASI' in r['untuk'] else re.sub(r'\s*/\s*',' atau ',u).replace(' (Dysmenorrhoea)','').lower()
        R.append({'s':'froti','b':[bahan(r['latin'],r['nama'],r['bagian'].split(',')[0])],'u':u[:1].upper()+u[1:],'k':[k],'c':re.sub(r'(?<=[a-z])(?=\d+/?\d* (cangkir|gelas|sdm|sdt))',' ',r['cara']),'q':'','h':r['hal'],'x':[r[z] for z in('dosis','larangan','peringatan','efek','interaksi')]})
    KL={};[KL.update(json.load(open(f,encoding='utf8'))) for f in glob.glob('klaim/[0-9]*.json')];seen=set()
    for r in PRODUK:
        kk=KL.get(r['jamu_effect'].strip());key=(r['jamu_brand_name'],r['company_name'],r['bahan jamu'])
        if key in seen: buang['produk ganda']+=1;continue
        seen.add(key)
        if 'pom.go.id' not in (r['jamu_source'] or '') or not r['bahan jamu'].strip(): buang['kolom rusak']+=1;continue
        if not kk or r['jamu_effect'] in('No data',''): buang['tanpa klaim']+=1;continue
        k=[x for x in kk['k'] if x in KODE][:2] or ['lain']
        if TOLAK.search(kk['u']+' '+r['jamu_effect']+' '+r['jamu_brand_name']) or 'seksual' in kk['k']: buang['disaring']+=1;continue
        bb=[bahan(re.sub(ORG,'',x),'',{'Rhizoma':'rimpang','Fructus':'buah','Folium':'daun','Cortex':'kulit batang','Herba':'herba','Semen':'biji','Radix':'akar','Oleum':'minyak','Lignum':'kayu','Flos':'bunga','Bulbus':'umbi'}.get(next(iter(re.findall(ORG,x)),''),'')) for x in r['bahan jamu'].split(',') if x.strip()]
        R.append({'s':'produk','b':bb,'u':kk['u'],'k':k,'c':'','q':'','m':f"{r['jamu_brand_name'].strip()}|{r['company_name'].strip()}"})
    for r in json.load(open('lolos.json',encoding='utf8')):
        kk=r['k'] if isinstance(r['k'],list) else [r['k']]
        if 'racun' in kk and not re.search(r'gigit|sengat|penawar|antidot|tegengif|keracunan',r['u']+r['q'],re.I) or TOLAK.search(str(r['u'])+' '+str(r['q'])+' '+str(r.get('c'))+' '+' '.join(x['d']+x['l'] for x in r['b'])) or 'kelamin' in kk: buang['disaring']+=1;continue
        bb=[bahan(x['l'],eja(x['d']) if r['s'] in('heyne1','heyne2','heyne3','heyne4','hasskarl','waitz') else x['d'],x['p']) for x in r['b'] if x['l'] or x['d']]
        if not bb: buang['tanpa nama bahan']+=1;continue
        k=[x for x in kk if x in KODE][:3] or ['lain'];R.append({'s':r['s'],'b':bb,'u':r['u'].strip().rstrip('.')[:1].upper()+r['u'].strip().rstrip('.')[1:],'k':k,'c':(r.get('c') or '').strip(),'q':r['q'].strip(),'w':r.get('w','')})
    use=C(i for r in R for i in {b[0] for b in r['b']} if i>=0)
    for r in R:
        f=0;gs={S[b[0]].split(' ')[0] for b in r['b'] if b[0]>=0}
        if r['s'] not in('froti','produk') and gs&RACUN: f|=1
        if BERAT.search(r['u']+' '+r['q']) or {'gula','tensi','kolesterol'}&set(r['k']): f|=2
        r['f']=f
    json.dump({n:c for n,c in ((S[i],c) for i,c in use.most_common()) if c>=3 and ' ' in n},open('butuh.json','w',encoding='utf8'),ensure_ascii=False)
    J={'src':[list(x) for x in SRC],'id':ID,'kode':KODE,'sp':[[n,IND.get(n,'')] for n in S],'r':[[r['s'],r['b'],r['u'],[KODE.index(x) for x in r['k']],r['c'],r['q'],r['f'],r.get('w') or r.get('m') or r.get('h') or '',r.get('x') or 0] for r in R]}
    s=json.dumps(J,ensure_ascii=False,separators=(',',':'));open('../public/data/jamu.json','w',encoding='utf8').write(s)
    import gzip;print(len(R),'catatan',len(S),'nama tumbuhan',round(len(s)/1e6,2),'MB gz',round(len(gzip.compress(s.encode()))/1e6,2));print(C(r['s'] for r in R));print(buang);print(C(k for r in R for k in r['k']).most_common());print('racun',sum(r['f']&1 for r in R),'berat',sum(r['f']>>1 for r in R),'multi',sum(len(r['b'])>1 for r in R),'butuh',len(json.load(open('butuh.json',encoding='utf8'))),sum(1 for n in json.load(open('butuh.json',encoding='utf8')) if n in IND))
