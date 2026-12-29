"""Ambil sumber terbuka untuk 13 budaya -> etno/raw/<id>.json  (Wikipedia id/en CC BY-SA + abstrak Europe PMC)"""
import json,re,sys,time,urllib.request,urllib.parse,urllib.error,pathlib
OUT=pathlib.Path('etno/raw');OUT.mkdir(parents=True,exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (compatible; open-research-script)'}
LAST=[0]
def get(u,p):
    """satu per satu, jeda 3 detik, patuh Retry-After"""
    for i in range(8):
        time.sleep(max(0,3-(time.time()-LAST[0])));LAST[0]=time.time()
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u+'?'+urllib.parse.urlencode(p),headers=UA),timeout=60))
        except urllib.error.HTTPError as e:
            err=e; time.sleep(int(e.headers.get('retry-after') or 20)+2 if e.code in(429,503) else 5)
        except Exception as e: err=e; time.sleep(5)
    print('GAGAL',str(err)[:80],str(p)[:120],flush=True);return {}
W=lambda l:f'https://{l}.wikipedia.org/w/api.php'
C={
'jawa':('Jawa','Javanese',"Memayu Hayuning Bawana|Sedulur papat lima pancer|Nrima|Tepa selira|Kejawen|Slametan|Gotong royong|Jamu|Beras kencur|Kunyit asam|Wedang jahe|Wedang uwuh|Wedang ronde|Gudeg|Pecel|Tempe|Gamelan|Macapat|Tembang Jawa|Beksan|Tari Bedaya|Tari Serimpi|Wayang kulit|Batik|Kawung|Joglo|Pranata mangsa|Primbon|Weton|Mitoni|Tedak siten|Kerokan|Lulur|Pencak silat|Egrang|Dakon|Jathilan|Sekaten|Ruwatan|Tapa brata|Ki Ageng Suryomentaram|Serat Wedhatama|Serat Centhini|Hamemayu Hayuning Bawono"),
'bali':('Bali','Balinese',"Tri Hita Karana|Tri Kaya Parisudha|Tat Twam Asi|Rwa Bhineda|Desa Kala Patra|Karma phala|Catur Purusa Artha|Subak|Banjar (Bali)|Nyepi|Galungan|Kuningan|Melukat|Melasti|Tumpek|Tumpek Uduh|Saraswati|Tari Kecak|Tari Barong|Tari Pendet|Tari Legong|Tari Rejang|Tari Baris|Tari Sanghyang|Gamelan Bali|Gamelan gong kebyar|Rindik|Genggong|Loloh cemcem|Lawar|Megibung|Ayam betutu|Jaja Bali|Boreh|Usada|Lontar|Sad Kertih|Asta Kosala Kosali|Ogoh-ogoh|Canang sari|Omed-omedan|Megoak-goakan|Penglipuran|Tenganan Pegringsingan|Kain gringsing|Jegog|Makepung"),
'sunda':('Sunda','Sundanese',"Silih asah, silih asih, silih asuh|Sunda Wiwitan|Tri Tangtu|Kampung Naga|Suku Baduy|Kasepuhan Ciptagelar|Seren taun|Pikukuh|Angklung|Kacapi suling|Suling Sunda|Karinding|Calung|Degung|Tembang Sunda Cianjuran|Jaipongan|Tari Merak|Pencak silat|Wayang golek|Lalapan|Karedok|Bandrek|Bajigur|Nasi timbel|Nasi tutug oncom|Oncom|Pepes|Peuyeum|Leuit|Imah panggung|Sanghyang Siksa Kandang Karesian|Pantun Sunda|Paribasa Sunda|Kaulinan barudak|Oray-orayan|Congklak|Rampak kendang|Ngaruat|Botram|Munggahan|Batik Garut|Totopeng|Rengkong|Cingcowong|Sisingaan|Someah hade ka semah"),
'batak':('Batak','Batak',"Dalihan Na Tolu|Tortor|Gondang|Gondang sabangunan|Ulos|Mangulosi|Rumah Bolon|Suku Batak Toba|Suku Batak Karo|Suku Batak Mandailing|Suku Batak Simalungun|Suku Batak Pakpak|Suku Batak Angkola|Naniura|Arsik|Saksang|Dali ni horbo|Andaliman|Itak gurgur|Mi gomak|Sasagun|Pustaha|Surat Batak|Parmalim|Debata Mulajadi na Bolon|Martumba|Tari Tortor|Gordang sambilan|Hasapi|Sarune|Umpasa|Anakhon hi do hamoraon di ahu|Hamoraon, hagabeon, hasangapon|Marga Batak|Danau Toba|Sigale-gale|Kerja tahun|Tari Piso Surit|Gendang Karo|Kidu-kidu|Cimpa|Terites|Minyak Karo|Oukup|Martarombo|Mangongkal holi|Lompat batu|Rumah Siwaluh Jabu"),
'aceh':('Aceh','Acehnese',"Tari Saman|Tari Seudati|Tari Ratoh Jaroe|Rapai|Rapai Geleng|Didong|Tari Likok Pulo|Tari Ranup lam Puan|Peusijuek|Meugang|Kenduri|Khanduri Blang|Kanduri laot|Panglima Laot|Keujruen Blang|Gampong|Meunasah|Mukim|Hikayat Aceh|Hikayat Prang Sabi|Kuah pliek u|Kuah beulangong|Ie bu peudah|Kanji rumbi|Mi aceh|Ayam tangkap|Eungkot paya|Sie reuboh|Asam sunti|Timphan|Keumamah|Kopi Gayo|Kopi Aceh|Rumoh Aceh|Kasab|Pinto Aceh|Rencong|Serune kalee|Geudeu-geudeu|Suku Aceh|Suku Gayo|Dalail Khairat|Adat bak Po Teumeureuhom|Kerawang Gayo|Smong|Nandong|Suku Simeulue|Tari Guel|Tari Bines|Mee caluk|Bungong jeumpa"),
'papua':('Papua','Papuan',"Papeda|Sagu|Ikan kuah kuning|Buah merah|Sarang semut|Matoa|Udang selingkuh|Tifa|Tari Sajojo|Tari Yospan|Yosim Pancar|Tari Musyoh|Tari Selamat Datang|Tari Suanggi|Noken|Koteka|Honai|Suku Asmat|Suku Biak|Suku Sentani|Suku Amungme|Suku Kamoro|Suku Korowai|Suku Marind|Suku Mee|Suku Moi|Suku Arfak|Suku Maybrat|Suku Waropen|Suku Muyu|Rumah Kaki Seribu|Kariwari|Sasi|Wor Biak|Ukiran Asmat|Bisj pole|Bakar batu|Festival Danau Sentani|Khombow|Ulat sagu|Egek|Sinole|Injak piring|Ararem|Snap mor|Pohon mansinam|Tradisi Papua"),
'betawi':('Betawi','Betawi',"Suku Betawi|Ondel-ondel|Lenong|Gambang kromong|Tanjidor|Palang pintu|Silat Betawi|Silat Beksi|Silat Cingkrik|Tari Topeng Betawi|Tari Yapong|Tari Lenggang Nyai|Tari Cokek|Bir pletok|Kerak telor|Soto Betawi|Nasi uduk|Asinan Betawi|Gado-gado|Pecak|Ketupat sayur|Roti buaya|Kembang goyang|Selendang mayang|Sayur gabus pucung|Laksa Betawi|Lebaran Betawi|Nyorog|Andilan|Sahibul hikayat|Pantun Betawi|Rebana|Samrah|Rumah Kebaya|Batik Betawi|Gigi balang|Setu Babakan|Buleng|Si Pitung|Keroncong Tugu|Maulid|Nujuh bulan|Bapukung|Gurindam|Condet|Wayang kulit Betawi|Kebaya encim|Sadariah"),
'dayak':('Dayak','Dayak',"Suku Dayak|Kaharingan|Huma Betang|Belom Bahadat|Rumah Betang|Rumah panjang|Tari Hudoq|Hudoq|Tari Gantar|Tari Kancet Papatai|Tari Kancet Lasan|Tari Gong|Tari Giring-giring|Manasai|Tari Mandau|Sape|Sampek|Kecapi Dayak|Garantung|Karungut|Gawai Dayak|Naik dango|Tiwah|Balian|Belian|Manugal|Tana Ulen|Tembawang|Bawang Dayak|Pasak bumi|Akar kuning|Juhu singkah|Wadi|Lemang|Bekasam|Kelakai|Daun sungkai|Tato Dayak|Telingaan aruu|Mandau|Dayak Kenyah|Dayak Kayan|Dayak Ngaju|Dayak Iban|Dayak Meratus|Dayak Kanayatn|Dayak Benuaq|Aruh Baharin|Besei kambe|Sepak sawut|Menyipet|Batang Garing|Ulap doyo|Adil ka' talino"),
'minahasa':('Minahasa','Minahasan',"Suku Minahasa|Mapalus|Si tou timou tumou tou|Sam Ratulangi|Tinutuan|Woku|Cakalang fufu|Rica-rica|Dabu-dabu|Kolintang|Tari Maengket|Maengket|Tari Kabasaran|Kabasaran|Tari Katrili|Tari Lenso|Tari Tumetenden|Musik bambu|Bia|Waruga|Watu Pinawetengan|Toar dan Lumimuut|Lumimuut|Opo Empung|Pengucapan syukur|Rumah Walewangko|Tulude|Figura|Bubur manado|Klappertaart|Panada|Milu siram|Cap tikus|Saguer|Nasi jaha|Binyolos|Bahasa Tombulu|Tonaas|Walian|Suku Tonsea|Suku Tombulu|Suku Tondano|Suku Tontemboan|Gohu|Es brenebon|Brenebon|Pasar Tomohon|Benteng Moraya"),
'bugis':('Bugis','Buginese',"Suku Bugis|Siri' na pacce|Siri|Sipakatau|Sipakatau sipakainge sipakalebbi|Pangadereng|Pappaseng|La Galigo|Sureq Galigo|Lontara|Aksara Lontara|Bissu|Tudang sipulung|Mappadendang|Maccera tappareng|Mappanre temme|Mappacci|Mabbarasanji|Tari Paduppa|Tari Pakarena|Tari Pattennung|Paraga|Sepak raga|Padendang|Gandrang bulo|Kacaping|Kecapi Bugis|Pinisi|Rumah panggung Bugis|Sao raja|Barongko|Burasa|Kapurung|Coto makassar|Pallubasa|Nasu likku|Nasu palekko|Sokko|Sarabba|Pallu mara|Cucuru|Bolu peca|Baje|Baju bodo|Lipa sabbe|Sutra Sengkang|Mallonjo|Mattojang|Maggiri|Tomanurung|Pananrang|Kajaolaliddong|Appalili|Massallo|Mallogo|Attoriolong"),
'toraja':('Toraja','Torajan',"Suku Toraja|Aluk Todolo|Aluk To Dolo|Tongkonan|Rambu Solo|Rambu tuka|Ma'nene|Tari Ma'badong|Ma'badong|Tari Pagellu|Pa'gellu|Tari Ma'gandangi|Tari Manganda|Pa'piong|Pa'piong|Pantollo pamarrasan|Pamarrasan|Deppa tori|Kopi Toraja|Tedong|Tedong bonga|Ukiran Toraja|Passura'|Tana Toraja|Toraja Utara|Londa|Lemo|Kete Kesu|Tau tau|Sisemba|Ma'lambuk|Pa'pompang|Pa'pelle|Pa'karombi|Karapasan|Tallu lolona|Tallu lolona Toraja|Misa' kada dipotuo pantan kada dipomate|To Balo|Lakipadada|Pasar Bolu|Merok|Mangrara banua|Tenun Toraja|Dangkot|Pokon|Sarong Toraja|Suling lembang"),
'melayu':('Melayu','Malay Riau',"Suku Melayu Indonesia|Suku Melayu|Tunjuk Ajar Melayu|Tenas Effendy|Gurindam dua belas|Raja Ali Haji|Adat bersendi syarak|Pantun|Syair|Zapin|Tari Zapin|Tari Persembahan|Tari Serampang Dua Belas|Joget|Ronggeng Melayu|Makyong|Mak yong|Kompang|Gambus|Ghazal|Dondang Sayang|Silat Melayu|Bubur pedas|Gulai asam pedas|Asam pedas|Tempoyak|Nasi lemak|Laksamana mengamuk|Roti jala|Lempuk|Bolu kemojo|Teh tarik|Air mata pengantin|Songket|Tenun Siak|Rumah Lontiak|Rumah Melayu|Selaso Jatuh Kembar|Tepuk tepung tawar|Makan berhidang|Petang megang|Petang belimau|Balimau kasai|Pacu jalur|Gasing|Layang-layang|Wau|Kenduri|Kayu gaharu|Belian|Bedekeh|Randai Kuantan|Lancang kuning|Rentak Bulian|Senapelan|Main puteri|Ulam"),
'dani':('Dani','Dani Baliem',"Suku Dani|Suku Lani|Suku Yali|Lembah Baliem|Festival Lembah Baliem|Bakar batu|Barapen|Honai|Noken|Koteka|Ubi jalar|Hipere|Pikon|Wamena|Kabupaten Jayawijaya|Rumah Honai|Wim Motok Mabel|Mumi Papua|Mumi Wamena|Kurulu|Distrik Kurulu|Tari Perang Papua|Sali (pakaian)|Yokal|Papua Pegunungan|Ebe'ai|Kaneke|Silimo|Pilamo|Wene|Buah merah|Pandanus conoideus|Kopi Wamena|Dead Birds (film 1963)|Dead Birds (1963 film)|Dani people|Dani languages|Baliem Valley|Western Dani|Lani people|Yali people|Earth oven|Noken bag|Pikon jew's harp|Taro"),
}
TOP=['filosofi kearifan lokal','makanan tradisional','minuman tradisional','obat tradisional tumbuhan','tari tradisional','alat musik tradisional','permainan tradisional','upacara adat','motif kain tenun batik','falsafah hidup petuah']
CATS=['Budaya {}','Masakan {}','Tarian {}','Suku {}']
def jurnal(q,n=40):
    d=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search',dict(query=q,format='json',resultType='core',pageSize=n))
    r=[]
    for x in d.get('resultList',{}).get('result',[]):
        a=re.sub('<[^>]+>','',x.get('abstractText') or '')
        if len(a)>300: r.append(dict(kind='jurnal',title=x['title'],url='https://doi.org/'+x['doi'] if x.get('doi') else f"https://europepmc.org/article/{x['source']}/{x['id']}",year=x.get('pubYear'),text=re.sub(r'\s+',' ',a)))
    return r
def clean(x):
    x=re.sub(r'<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>|<gallery.*?</gallery>|<math.*?</math>','',x,flags=re.S)
    for _ in range(6): x=re.sub(r'\{\{[^{}]*\}\}','',x)
    x=re.sub(r'\{\|.*?\|\}','',x,flags=re.S)
    x=re.sub(r'\[\[(?:Berkas|File|Gambar|Image|Kategori|Category):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]','',x,flags=re.I)
    x=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',x);x=re.sub(r'\[https?://\S+ ?([^\]]*)\]',r'\1',x)
    x=re.sub(r"'{2,}|<[^>]+>",'',x);x=re.split(r'\n==+ *(?:Referensi|Rujukan|Pranala luar|Catatan kaki|References|External links|See also|Lihat pula|Bacaan lanjut\w*|Further reading) *==+',x)[0]
    return re.sub(r'\n{2,}','\n',re.sub(r'[ \t]+',' ',x)).strip()
def pull(l,D,pri,**g):
    """satu permintaan -> isi hingga 50 halaman"""
    p=dict(action='query',prop='revisions|info',rvprop='content',rvslots='main',inprop='url',redirects=1,format='json',**g);c={}
    for _ in range(6):
        d=get(W(l),{**p,**c})
        for x in d.get('query',{}).get('pages',{}).values():
            if x.get('ns')!=0 or 'revisions' not in x: continue
            t=clean(x['revisions'][0]['slots']['main'].get('*',''))
            if len(t)>250 and (x['fullurl'] not in D or D[x['fullurl']]['pri']<pri): D[x['fullurl']]=dict(kind='wiki-'+l,title=x['title'],url=x['fullurl'],text=t,pri=pri)
        c=d.get('continue')
        if not c: break
def run(k):
    f=OUT/f'{k}.json'
    if f.exists(): return
    idn,en,seed=C[k];D={};S=seed.split('|');nm='suku Dani Baliem' if k=='dani' else idn
    for i in range(0,len(S),45): pull('id',D,3,titles='|'.join(S[i:i+45]))
    if k=='dani': pull('en',D,3,titles='|'.join(S[-18:]))
    for q in TOP: pull('id',D,1,generator='search',gsrsearch=f'{q} {nm}',gsrlimit=20)
    for q in ['traditional food','dance music','philosophy ritual','traditional medicine']: pull('en',D,1,generator='search',gsrsearch=f'{en} Indonesia {q}',gsrlimit=12)
    for c in CATS: pull('id',D,2,generator='categorymembers',gcmtitle='Kategori:'+c.format(idn),gcmlimit=50,gcmtype='page')
    for u in list(D):
        p=D[u];n=len(re.findall(r'\b(%s|%s)'%(idn,en.split()[0]),p['text']+' '+p['title']));p['hits']=n
        if n<(1 if p['pri']==3 else 2): del D[u]
    J=[]
    for q in [f'("{en.split()[0]}" OR "{idn}") AND Indonesia AND (ethnobotany OR "medicinal plants" OR "traditional medicine")',f'("{en.split()[0]}") AND Indonesia AND (culture OR "local wisdom" OR dance OR music OR "traditional food" OR philosophy)']:
        J+=jurnal(f'(TITLE_ABS:({q.split(" AND ")[0]})) AND '+' AND '.join(q.split(' AND ')[1:]))
    J=[j for j in {x['url']:x for x in J}.values() if re.search(r'\b(%s|%s)'%(idn,en.split()[0]),j['title']+j['text'])]
    f.write_text(json.dumps(list(D.values())+J,ensure_ascii=False,indent=0),encoding='utf8')
    print(k,'wiki',len(D),'jurnal',len(J),'karakter',sum(len(x['text']) for x in list(D.values())+J),flush=True)
for k in (sys.argv[1:] or C): run(k)
