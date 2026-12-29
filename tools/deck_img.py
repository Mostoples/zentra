"""Aset gambar PPT -> presentasi/img"""
import pathlib,sys
from PIL import Image,ImageDraw,ImageFilter
from playwright.sync_api import sync_playwright
O=pathlib.Path('presentasi/img');O.mkdir(parents=True,exist_ok=True);ID='jawa bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani'.split()
def rnd(im,r):
    m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*2,fill=255);im=im.convert('RGBA');im.putalpha(m.resize(im.size,3));return im
for i in ID:rnd(Image.open(f'assets-src/motif/{i}.png').convert('RGB').resize((360,360),3),180).save(O/f'dot-{i}.png')
def shade(im,l):   # gelap di kiri agar teks terbaca
    g=Image.new('L',(im.width,1));[g.putpixel((x,0),int(l*max(0,1-x/im.width*1.12)**.7)) for x in range(im.width)];return Image.composite(Image.new('RGB',im.size,'#091820'),im,g.resize(im.size))
shade(Image.open('assets-src/still/cover.jpg').convert('RGB').resize((2560,1440)),235).save(O/'cover.jpg',quality=90)
d=Image.open('assets-src/still/dusk.jpg').convert('RGB');w=int(d.height*5.3/4.4);x=int(d.width*.60-w/2);rnd(d.crop((x,0,x+w,d.height)).resize((1590,1320),3),50).save(O/'dusk.png')
k=Image.open('assets-src/still/keluarga-alpha.png');k.thumbnail((2600,2600),3);k.save(O/'keluarga.png');Image.open('assets-src/still/exploded.webp').save(O/'exploded.png')
h=Image.open('assets-src/render/hero-bugis.png');h.crop(h.getbbox()).save(O/'hero-bugis.png')
for n,f in enumerate(('a0','a2','a3'),1):
    im=Image.open(f'assets-src/{f}.png').convert('RGB');im=im.resize((780,1688),3);rnd(im,70).save(O/f'app{n}.png')
g=Image.open('assets-src/game.png').convert('RGB');r=4.88/2.3;hh=int(g.width/r);y=(g.height-hh)//2;rnd(g.crop((0,y,g.width,y+hh)).resize((1464,690),3),40).save(O/'game.png')
S=Image.new('RGB',(2560,1440),'#12222b');s=360   # penutup: mosaik ubin di kanan
T=[Image.open(f'assets-src/motif/{i}.png').convert('RGB').resize((s,s),3) for i in ID];n=0
for c in range(4):
    for q in range(4):
        if n<13:S.paste(rnd(T[n],34),(2560-(4-c)*s+0,q*s),rnd(T[n],34));n+=1
        else:S.paste(rnd(T[[0,5,10][n-13]],34),(2560-(4-c)*s,q*s),rnd(T[0],34));n+=1
S.save(O/'ending.jpg',quality=90)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport=dict(width=600,height=600));g.set_content('<body style="margin:0;background:#fff">'+open('assets-src/qr-home.svg').read().replace('<svg','<svg style="width:600px;height:600px"',1));g.screenshot(path=str(O/'qr.png'));b.close()
