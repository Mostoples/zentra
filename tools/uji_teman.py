"""Uji halaman Teman di peramban tanpa server: python tools/uji_teman.py -> qa/teman*.png
Pengenal suara dan pembaca suara diganti tiruan supaya hasilnya tetap; mutu pengenalan suara asli tidak diuji di sini."""
import sys
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8')
URL='http://localhost:5055/teman/?solo&etno=jawa&telinga=peramban'; ok=[0,0]
def c(x,m):
    ok[0 if x else 1]+=1
    print('  lulus' if x else '  GAGAL',m)
# SR tiruan: mode 'ok' | 'tolak' | 'tanpamik' | 'diam' (selesai sendiri seperti Chrome saat sunyi)
SR="""(mode)=>`window.__n=0;window.__sr=null;delete window.SpeechRecognition;class F{start(){window.__n++;window.__sr=this;const m='${mode}';if(m==='tolak'||m==='tanpamik')setTimeout(()=>{this.onerror?.({error:m==='tolak'?'not-allowed':'audio-capture'});this.onend?.()},60);if(m==='diam')setTimeout(()=>{this.onerror?.({error:'no-speech'});this.onend?.()},300)}abort(){setTimeout(()=>this.onend?.(),20)}ucap(s,f=true){const r=[{transcript:s}];r.isFinal=f;this.onresult?.({results:[r]})}}window.webkitSpeechRecognition=F;`"""
def skrip(m):
    if m=='tiada': return "Object.defineProperty(window,'webkitSpeechRecognition',{value:undefined});Object.defineProperty(window,'SpeechRecognition',{value:undefined});"
    return SR.split('=>`')[1][:-1].replace('${mode}',m)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--disable-gpu','--mute-audio']); galat=[]
    def buka(w=1440,h=900,sr='ok',**k):
        x=b.new_context(viewport={'width':w,'height':h},**k); g=x.new_page(); g.add_init_script(skrip(sr)); g.on('pageerror',lambda e:galat.append(str(e)[:300])); g.on('console',lambda m:m.type=='error' and '404' not in m.text and galat.append(m.text[:300]))
        g.goto(URL); g.wait_for_timeout(900); return g
    st=lambda g:g.inner_text('#st'); s=lambda g:g.evaluate('TEMAN.s')
    def kirim(g,t): g.fill('#tx',t); g.press('#tx','Enter')
    def tunggu(g,j,t=25000):
        try: g.wait_for_function(j,timeout=t); return True
        except Exception: return False
    for w,h in((1440,900),(390,844),(320,640)):
        print(w); g=buka(w,h); c(g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,'tidak meluap ke samping'); g.screenshot(path=f'qa/teman_{w}a.png',full_page=True)
        kecil=g.evaluate("[...document.querySelectorAll('main button,main a,main select,main input')].filter(e=>e.offsetHeight&&e.getBoundingClientRect().height<(e.type==='range'?24:44)).map(e=>e.id||e.textContent)"); c(not kecil,f'sasaran sentuh cukup besar {kecil}')
        kirim(g,'dadaku sakit banget'); g.wait_for_timeout(700); c(g.locator('.tol[href="tel:119"]').count()==1,'kartu 119 muncul'); g.wait_for_timeout(2500); g.screenshot(path=f'qa/teman_{w}b.png'); c(g.evaluate('document.documentElement.scrollWidth-innerWidth')<=0,'tidak meluap setelah kartu'); g.context.close()
    print('suara'); g=buka(); g.click('#ak'); c(tunggu(g,"TEMAN.s==='dengar'"),'mulai lalu mendengarkan')
    g.evaluate("window.__a=__sr;__sr.ucap('aku susah',false)"); g.wait_for_timeout(100); c(s(g)=='simak','menyimak'); g.evaluate("__sr.ucap('aku susah tidur')"); c(tunggu(g,"TEMAN.s==='bicara'",4000),'menjawab ucapan')
    n=g.locator('#log .kamu').count(); g.evaluate("__a.ucap('hasil terlambat')"); g.wait_for_timeout(1200); c(g.locator('#log .kamu').count()==n and 'terlambat' not in g.inner_text('#log'),'hasil terlambat dari pengenal lama diabaikan')
    for e in('bali','papua','toraja'):
        if g.locator(f'#bd option[value={e}]').count(): g.select_option('#bd',e); g.wait_for_timeout(250)
    c(s(g) in('bicara','dengar'),'ganti budaya saat bicara tidak memutus'); g.screenshot(path='qa/teman_budaya.png'); g.click('#lcd'); g.wait_for_timeout(100); c(s(g)=='dengar','menyela lewat layar jam'); g.click('#ak'); g.wait_for_timeout(100); c(s(g)=='tidur','akhiri'); g.context.close()
    print('jawaban sapaan'); g=buka(); g.click('#ak'); tunggu(g,"TEMAN.s==='dengar'"); kirim(g,'gitu deh'); g.wait_for_timeout(1200); c('belum paham' not in g.inner_text('#log'),'jawaban atas sapaan ditanggapi sebagai cerita'); g.context.close()
    print('mikrofon ditolak'); g=buka(sr='tolak'); g.click('#ak'); tunggu(g,"document.querySelector('#log .gal')"); g.wait_for_timeout(300); c('belum diizinkan' in g.inner_text('#log'),'pesan jelas'); c('Mendengarkan' not in st(g),'status tidak mengaku mendengarkan: '+st(g)); g.screenshot(path='qa/teman_tolak.png'); kirim(g,'aku pusing'); g.wait_for_timeout(1500); c('Pusing sering' in g.inner_text('#log'),'mengetik tetap jalan'); g.click('#ak'); g.wait_for_timeout(100); m=g.evaluate('__n'); g.click('#ak'); tunggu(g,f'__n>{m}',9000); c(g.evaluate('__n')>m,'mencoba mikrofon lagi saat dimulai ulang'); g.context.close()
    print('tanpa mikrofon'); g=buka(sr='tanpamik'); g.click('#ak'); tunggu(g,'__n>0'); g.wait_for_timeout(2000); c(g.evaluate('__n')==1,f"tidak mengulang tanpa henti ({g.evaluate('__n')} kali)"); g.context.close()
    print('tanpa SpeechRecognition'); g=buka(sr='tiada'); c('belum bisa mengenali' in g.inner_text('#prv'),'penjelasan'); g.click('#ak'); g.wait_for_timeout(7000); c('Mendengarkan' not in st(g),'status: '+st(g)); kirim(g,'aku capek'); g.wait_for_timeout(1000); c(g.locator('#log .zen').count()>=2,'menjawab ketikan'); g.context.close()
    print('ketik cepat'); g=buka(); T=['aku pengen mati','halo','aku pusing','aku capek','aku susah tidur']
    for t in T: kirim(g,t); g.wait_for_timeout(40)
    g.wait_for_timeout(1500); c(g.locator('#log .kamu').count()==5,'semua pesan tampil'); c(g.locator('.tol').count()==1,'kartu krisis tidak hilang walau pesan disusul'); z=g.locator('#log .zen').all_inner_texts(); c(z and 'tidur' in z[-1] and len(z)<=1,f'hanya jawaban terakhir yang diucapkan {z}'); g.screenshot(path='qa/teman_cepat.png'); g.context.close()
    print('waktu (jam dipercepat)'); 
    x=b.new_context(); g=x.new_page(); g.clock.install(); g.add_init_script(skrip('diam')); g.goto(URL); g.clock.run_for(1000); kirim(g,'bantu aku napas pelan'); g.clock.run_for(13000); a=s(g); g.clock.run_for(46000); c(a!='tidur' and s(g)!='tidur',f'latihan napas tidak terputus di detik 45 ({a} -> {s(g)})'); g.clock.run_for(75000); c(s(g)=='tidur','berhenti mendengarkan setelah sunyi, walau pengenal menyala ulang: '+s(g)); c('Selesai' in g.inner_text('#log'),'latihan napas selesai utuh'); x.close()
    x=b.new_context(); g=x.new_page(); g.clock.install(); g.add_init_script(skrip('tiada')); g.goto(URL); g.clock.run_for(1000); kirim(g,'bantu aku napas pelan'); g.clock.run_for(62000); c(s(g)!='tidur','latihan napas utuh tanpa pengenal suara: '+s(g)); x.close()
    print('papan ketik dan aksesibilitas'); g=buka(); u=[]
    for _ in range(22):
        g.keyboard.press('Tab'); u.append(g.evaluate("(()=>{const e=document.activeElement,r=getComputedStyle(e);return [e.id||e.textContent.trim().slice(0,24),!!(e.getAttribute('aria-label')||e.labels?.length||e.textContent.trim()),r.outlineStyle!=='none'&&parseFloat(r.outlineWidth)>0]})()"))
    n=[x[0] for x in u]; print('  urutan',n); c(all(i in n for i in('lcd','ak','tx','g-hr','bd')),'semua kendali terjangkau'); c(all(x[1] for x in u if x[0]),'semua punya nama'); c(all(x[2] for x in u if x[0] and 'Bi' not in x[0][:26][-2:]),f'fokus terlihat {[x[0] for x in u if not x[2]]}')
    g.focus('#lcd'); g.keyboard.press('Enter'); g.wait_for_timeout(200); c(s(g)!='tidur','Enter pada layar jam memulai'); g.screenshot(path='qa/teman_fokus.png'); g.context.close()
    print('gerak dikurangi'); J="document.querySelector('#lcd canvas').toDataURL()"
    for m in('reduce','no-preference'):
        g=buka(reduced_motion=m)
        a=g.evaluate(J); g.wait_for_timeout(1300); d=g.evaluate(J); c((a==d)==(m=='reduce'),f'{m}: layar {"diam" if a==d else "bergerak"}'); g.context.close()
    c(not galat,f'tanpa galat JS {galat}'); b.close()
print(f'{ok[0]} lulus, {ok[1]} gagal'); sys.exit(1 if ok[1] else 0)
