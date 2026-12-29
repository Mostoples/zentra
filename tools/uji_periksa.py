# Uji pemeriksaan terpandu: python tools/uji_periksa.py [url]
import sys
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:5055';ok=[];cek=lambda n,b:(ok.append(b),print('lulus' if b else 'GAGAL',n))
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1.5,service_workers='block');er=[]
    def buka(q):
        g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)[:200]));g.goto(U+'/app/?'+q);g.wait_for_timeout(600);g.wait_for_timeout(1500);return g
    s=lambda g,n:(g.wait_for_timeout(600),g.screenshot(path=f'qa/periksa_{n}.png'))
    g=buka('demo&etno=jawa');g.locator('#s-home .prk').scroll_into_view_if_needed();s(g,0);g.click('#s-home .prk');s(g,1)
    g.click('[data-b=jiwa]');cek('darurat jiwa 119',g.get_attribute('.tel','href')=='tel:119');s(g,2);g.click('#bl');g.click('#lj');s(g,3);g.click('#p3');g.wait_for_selector('#ul',timeout=60000);cek('simulasi memberi hasil','simulasi' in g.inner_text('.besar'));g.click('#lj')
    for i in range(8):g.click('#kt');g.wait_for_timeout(3400)
    g.wait_for_selector('#kt:disabled',timeout=20000);cek('napas 16',g.inner_text('#kt b')=='16');s(g,4);g.click('#lw');g.click('[data-c="0"]');g.click('[data-c="3"]');g.click('#sl [data-v="2"]');s(g,5);g.click('#lj');t=g.inner_text('.lap');cek('tingkat 2','Tunjukkan ke tenaga kesehatan' in t);cek('berlabel contoh','bukan data pemeriksaan' in t);cek('contoh tidak disimpan',g.evaluate("!JSON.parse(localStorage['zentra.v1']||'{}').periksa"))
    s(g,6);g.pdf(path='qa/periksa.pdf',format='A4',margin={k:'16mm' for k in('top','bottom','left','right')});g.click('#xx');cek('tertutup',not g.evaluate("document.querySelector('#dlg').open"));g.close()
    g=buka('periksa&etno=bali');g.click('#lj');g.click('#p2');g.click('#ml');g.wait_for_timeout(31000);g.fill('#hn','56');g.click('#hf button');cek('manual 112',g.inner_text('.besar b')=='112');g.click('#lj');g.click('#lw');g.click('#lj');t=g.inner_text('.lap');cek('nadi di luar rentang','di luar rentang umum' in t and 'Pantau beberapa hari' in t);cek('tersimpan di perangkat',g.evaluate("JSON.parse(localStorage['zentra.v1']).periksa[0].nadi")==112);s(g,7)
    cek('tanpa galat JS '+str(er),not er);b.close()
print(sum(ok),'lulus',len(ok)-sum(ok),'gagal')
