"""QA aplikasi: python tools/shot_app.py [budaya] [lebar] -> qa/app.png (kisi semua layar) + assets-src/a0..a4.png"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
et=sys.argv[1] if len(sys.argv)>1 else 'jawa';W=int(sys.argv[2]) if len(sys.argv)>2 else 390;K=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11']);g=b.new_page(viewport={'width':W,'height':844},device_scale_factor=2);g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('response',lambda r:r.status>399 and print(r.status,r.url))
    def s(n,full=False):g.screenshot(path=f'assets-src/{n}.png',full_page=full);K.append(n);o=g.evaluate("[document.documentElement.scrollWidth,document.querySelector('#dlg').scrollWidth-document.querySelector('#dlg').clientWidth]");(o[0]>W or o[1]>0) and print('LUAP',n,o)
    g.goto(f'http://localhost:5055/app/?demo&etno={et}');g.wait_for_timeout(4500);s('a0');s('a0f',True)
    g.click('[data-t=pulse]');g.wait_for_timeout(1200);g.wait_for_timeout(33000);s('a1')
    g.click('[data-t=laku]');g.wait_for_timeout(4500);s('a2')
    for i,n,w in((0,'a3',3700),(1,'g1',2300),(2,'g2',1800),(3,'g3',1500),(4,'g4',2500)):
        g.click(f'#lakus [data-l="{i}"]');g.wait_for_timeout(w);s(n);g.click('#xx')
    g.click('[data-t=trend]');g.wait_for_timeout(700);s('a4');g.click('[data-t=me]');g.wait_for_timeout(600);s('a5')
    g.click('[data-t=today]');g.click('#ciB');g.wait_for_timeout(500);s('g5');g.click('#ci button');g.wait_for_timeout(300);g.click('#s-today [data-pick]');g.wait_for_timeout(600);s('g6')
    g.goto('http://localhost:5055/app/');g.wait_for_timeout(1500);g.keyboard.press('Escape');g.wait_for_timeout(2500);s('g7');b.close()
H=640;I=[Image.open(f'assets-src/{n}.png').convert('RGB') for n in K if n!='a0f'];w=round(H*W/844);S=Image.new('RGB',(7*(w+8),2*(H+8)),'#777')
for k,i in enumerate(I):S.paste(i.resize((w,H),3),(k%7*(w+8),k//7*(H+8)))
S.save('qa/app.png');print(len(I))
