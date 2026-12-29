"""Uji aplikasi satu alamat dengan jam BLE tiruan (bukan perangkat nyata): python tools/uji_spa.py [url]"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:5055';ok=[0,0]
def T(n,c,x=''):
    ok[0 if c else 1]+=1
    if not c: print('GAGAL',n,x)
M='''if(top===self)(()=>{let L=null,DL=null;const enc=(h,c)=>new DataView(new Uint8Array([c?6:4,h]).buffer);window.kirim=(h,c=true)=>L&&L({target:{value:enc(h,c)}});window.putus=()=>{L=null;DL&&DL()};window.n=0;
const ch={addEventListener:(t,f)=>L=f,startNotifications:async()=>{},readValue:async()=>new DataView(new Uint8Array([87]).buffer),writeValue:async()=>{}};const d={name:'ZENTRA-01',addEventListener:(t,f)=>DL=f,gatt:{connect:async()=>{window.n++;return{getPrimaryService:async()=>({getCharacteristic:async()=>ch})}},disconnect(){}}};
Object.defineProperty(navigator,'bluetooth',{value:{requestDevice:async()=>d,getDevices:async()=>[]}})})()'''
F=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu']);c=b.new_context(viewport={'width':390,'height':844},service_workers='block',has_touch=True,is_mobile=True);c.add_init_script(M);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.on('response',lambda r:r.status>=400 and not r.url.endswith('/sehat') and er.append(f'{r.status} {r.url} dari {r.request.frame.url}'))
    def S(n): g.wait_for_timeout(450);g.screenshot(path=f'qa/u_{n}.png');F.append(f'qa/u_{n}.png')
    H=lambda r:(g.evaluate('r=>location.hash="#/"+r',r),g.wait_for_timeout(500))
    g.goto(U+'/?etno=jawa');g.wait_for_timeout(1500);T('awal kosong','mulai hari ini' in g.inner_text('#st'));T('5 tab',g.locator('#nav a').count()==5);S('awal')
    g.click('#s-home .lv');g.wait_for_timeout(500);S('jam');g.click('#lj2 [data-sn=con]');g.wait_for_timeout(400);g.evaluate('window.iv=setInterval(()=>kirim(64+Math.round(Math.random()*2)),500)');g.wait_for_timeout(900);T('terhubung',g.evaluate("SNOK=document.querySelector('#s-home .lv').className")=='lv on');g.click('#cl')
    g.evaluate('window.tanda=1')
    for r in('sehat','tara','jamu','skrining','budaya','game','simulasi','jelajah','saya'):
        H(r);g.wait_for_timeout(2600 if r in('tara','game','simulasi') else 900);T('hidup di '+r,g.evaluate('n')==1 and g.evaluate("document.querySelector('.lv').className")=='lv on');T('nav di '+r,(g.locator('#nav').bounding_box()['y']<844)==(r not in('game','simulasi')))
        if r in('tara','game'):
            f=next(x for x in g.frames if ('/teman/' if r=='tara' else '/game/') in x.url);T('nadi masuk '+r,f.evaluate('window.NADI&&NADI.hr>=64&&NADI.state')=='on');
            if r=='tara': T('Tara memakai nadi',f.inner_text('#o-hr') in('64 bpm','65 bpm','66 bpm'));f.fill('#tx','aku susah tidur');f.click('#kt button');g.wait_for_timeout(2500);T('Tara menjawab',f.locator('#log .zen').count()>0);S('tara')
        T('lebar '+r,g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    T('tak pernah dimuat ulang',g.evaluate('tanda')==1);T('nama & baterai','ZENTRA-01' in g.inner_text('.kj') and '87' in g.inner_text('.kj'));T('bingkai dibuang',len(g.frames)<=2);S('saya')
    H('sehat');g.wait_for_timeout(31000);T('hasil istirahat','Denyut istirahat' in g.inner_text('#pr'),g.inner_text('#pr'));T('tersimpan',g.evaluate("JSON.parse(localStorage['zentra.v1']).days.at(-1).rhr") in(64,65,66));S('sehat')
    g.evaluate('putus()');g.wait_for_timeout(2600);T('sambung ulang',g.evaluate('n')==2)
    # tautan antarbagian dan tombol kembali
    H('jelajah');g.fill('#cq','temulawak');g.press('#cq','Enter');g.wait_for_timeout(1800);f=next(x for x in g.frames if '/jamu/' in x.url);T('cari jamu',f.input_value('#q')=='temulawak' and f.locator('article').count()>3);S('jamu');f.locator('.wy summary').first.click();g.wait_for_timeout(400);T('alasan jamu',f.locator('.wy .wf').count()>0)
    g.click('.bk');g.wait_for_timeout(500);T('kembali',g.evaluate('location.hash')=='#/jelajah')
    H('budaya');g.wait_for_timeout(900);f=next(x for x in g.frames if '/budaya/' in x.url);f.click('[data-e=bali]');g.wait_for_timeout(600);T('budaya sinkron',g.evaluate("document.documentElement.dataset.etno")=='bali');H('');S('bali')
    # data contoh, alasan status, check-in
    g.goto(U+'/?demo&etno=jawa');g.wait_for_timeout(1300);g.click('[data-a=xai]');g.wait_for_timeout(400);v=[float(x.replace(',','.')) for x in g.locator('.xa b').all_inner_texts()];T('alasan berjumlah',abs(sum(v[:-1])-v[-1])<.025,v);S('kenapa');g.click('#cl')
    g.click('.bt[data-a=ci]');S('checkin');g.click('#ci .pill');g.wait_for_timeout(400);T('check-in tersimpan',g.locator('#toast.on').count()==1)
    g.click('#note [data-l]');g.wait_for_timeout(1200);S('laku');g.click('#xx');g.click('#s-home [data-a=prk]');S('periksa');g.keyboard.press('Escape')
    for a,h in(('/app/','#/'),('/jamu/?k=gula','#/jamu?k=gula'),('/teman/','#/teman'),('/skrining/','#/skrining'),('/game/','#/game')):
        g.goto(U+a);g.wait_for_timeout(900);T('alamat lama '+a,g.evaluate('location.pathname')=='/' and (h=='#/' or g.evaluate('location.hash')==h),g.url)
    T('tanpa galat',not er,er);b.close()
w=min(len(F),12);o=Image.new('RGB',(390*6,844*2))
for i,f in enumerate(F[:12]):o.paste(Image.open(f).convert('RGB'),(i%6*390,i//6*844))
o.resize((1980,1428)).save('qa/uji_spa.jpg',quality=86);print(ok[0],'lulus',ok[1],'gagal')
