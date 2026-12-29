import sys
from playwright.sync_api import sync_playwright
from PIL import Image
HP='touch' in sys.argv;U=[a for a in sys.argv[1:] if a.startswith('http')];U=U[0] if U else 'http://localhost:5055';W,H=(390,844) if HP else (1366,768);F=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);c=b.new_context(viewport={'width':W,'height':H},has_touch=HP,is_mobile=HP);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:400]));g.on('console',lambda m:er.append(m.text[:500]) if m.type=='error' else 0)
    def S(): f=f'qa/sm_{len(F):02}.png';g.screenshot(path=f);F.append(f)
    def K(t): g.locator(f'#pl button:has-text("{t}")').click()
    def J(t,ms=25000): g.wait_for_function('t=>document.querySelector("#jd").textContent.includes(t)',arg=t,timeout=ms)
    def tk(i): g.wait_for_function('SM.kn.length>0');g.evaluate('i=>SM.kn[i][2]()',i)
    g.goto(U+'/simulasi/?test&etno=jawa');g.wait_for_selector('#mulai:not([disabled])',timeout=30000);g.wait_for_timeout(700);S();g.click('#mulai');g.wait_for_timeout(700);S();K('Kencangkan');K('Kencangkan');g.wait_for_timeout(500);S();J('64');K('Mulai');J('Berangkat');K('Jalan kaki');g.wait_for_timeout(1800);S();J('terkumpul');K('Lanjutkan')
    J('duduk');g.wait_for_timeout(900);S();tk(0);g.wait_for_timeout(1300)
    g.evaluate('window._i=setInterval(()=>SM.layar.ketuk&&SM.layar.ketuk(),950)');g.wait_for_timeout(3000);S();J('terputus');g.evaluate('clearInterval(_i)');K('Lanjutkan');J('Ulangan');tk(1);g.wait_for_timeout(500);S();tk(0);g.wait_for_timeout(3600);S();J('turun');K('Kerjakan');J('makan');g.wait_for_timeout(400);S();K('Mi goreng');g.wait_for_timeout(400);S();K('Lanjutkan');J('Lari')
    g.evaluate('window._i=setInterval(()=>{SM.layar.ketuk&&SM.B.hr<144&&SM.layar.ketuk()},230)');g.wait_for_timeout(5000);S();J('Selesai',60000);g.evaluate('clearInterval(_i)');K('Lanjutkan');J('Bicara');K('Aku cemas');g.wait_for_timeout(600);S();K('Sudah');J('tidur');g.wait_for_timeout(500);S();K('Taruh');g.wait_for_timeout(1500);S();K('Lihat hasil');g.wait_for_timeout(500);S();g.locator('#rkI').screenshot(path='qa/sm_rekap.png')
    v=[int(x) for x in g.locator('.wf b').all_inner_texts()];print('jumlah cocok',sum(v[:-1])==v[-1],v,'lebar',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.click('#lg');J('Pasang');print('fps',g.evaluate("new Promise(r=>{let n=0,t=performance.now();(function f(){if(++n<90)requestAnimationFrame(f);else r(Math.round(90000/(performance.now()-t)))})()})"),'galat',er);b.close()
w,h=(230,498) if HP else (640,360);k=8 if HP else 3;L=Image.new('RGB',(w*k,h*((len(F)+k-1)//k)))
for i,f in enumerate(F):L.paste(Image.open(f).convert('RGB').resize((w,h)),(i%k*w,i//k*h))
L.save('qa/simulasi_hp.jpg' if HP else 'qa/simulasi.jpg',quality=87)
