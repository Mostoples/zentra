import sys
from playwright.sync_api import sync_playwright
B=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:5055';ok=no=0
def T(n,c,i=''):
    global ok,no
    if c: ok+=1
    else: no+=1;print('GAGAL',n,i)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome')
    for nm,W,H in(('d',1400,950),('m',390,844)):
        c=b.new_context(viewport={'width':W,'height':H});g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto(B+'/jamu/?solo');g.wait_for_selector('article');g.screenshot(path=f'qa/jamu_{nm}0.png')
        g.click('#kel button:has-text("Batuk")');g.locator('.wy summary').first.click();g.wait_for_timeout(200);T('alasan',g.locator('.wf b').count()>3);v=[int(x.replace('−','-').replace('+','')) for x in g.locator('.wy[open] .wf b').all_inner_texts()];T('jumlah tampil',sum(v[:-1])==v[-1],v);g.screenshot(path=f'qa/jamu_{nm}1.png',full_page=False)
        g.locator('article').first.screenshot(path=f'qa/jamu_{nm}k.png')
        if not g.locator('#pf').get_attribute('open') is not None: g.click('#pf summary')
        n0=g.inner_text('#cnt');g.check('#prof input[value=hamil]');T('hamil menahan',g.inner_text('#cnt')!=n0);g.click('#th summary');g.locator('#th').screenshot(path=f'qa/jamu_{nm}t.png') if nm=='m' else 0;g.uncheck('#prof input[value=hamil]')
        g.locator('[data-sp]').first.click();g.wait_for_timeout(250);T('tumbuhan',g.locator('.pl').count()==1);g.screenshot(path=f'qa/jamu_{nm}2.png');g.click('#tut');g.click('#kel button:has-text("Semua")');g.fill('#q','temulawak');g.wait_for_timeout(500);T('cari',g.locator('article').count()>5);T('lebar',g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        g.goto(B+'/skrining/?solo');g.screenshot(path=f'qa/skr_{nm}0.png');g.click('#go');T('tolak kosong',len(g.inner_text('#er'))>5)
        def isi(d,r):
            for k,x in d.items(): g.select_option('#jk',x) if k=='jk' else g.fill('#'+k,str(x))
            for k,x in r.items(): g.locator(f'[name={k}][value="{x}"]').check(force=True)
            g.click('#go');g.wait_for_timeout(200)
        R=dict(gerak=0,sayur=0,rokok=1,manis=1,tidur=1,kel=2,gulaT=0,dm=0,obat=0,sakitJ=0);isi(dict(usia=48,jk='l',tb=168,bb=82,pinggang=99,sis=144,dia=92),R);t=g.inner_text('#h');T('skor 14','14 dari 26' in t,t[:300]);T('4 kartu',g.locator('.kr').count()>=5)
        for x in g.locator('.ub input').all(): x.check()
        T('andaikan','menjadi' in g.inner_text('#ubh'));g.locator('.kol').screenshot(path=f'qa/skr_{nm}1.png')
        isi(dict(usia=14,sis='',dia=''),R);T('di bawah 18','belum berlaku' in g.inner_text('#h') and 'dari 26' not in g.inner_text('#h'));T('lebar skr',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));T('tanpa galat',not er,er)
    b.close();print(ok,'lulus',no,'gagal')
