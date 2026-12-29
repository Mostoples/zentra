# Paket logo ZENTRA: python tools/logo.py -> logo/*.svg, *.png (huruf sudah menjadi garis, tidak perlu font)
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from playwright.sync_api import sync_playwright as P
f=inst(TTFont('public/assets/fonts/dmsans.woff2'),{'wght':500,'opsz':40});G=f.getGlyphSet();C=f.getBestCmap();U=f['head'].unitsPerEm;CAP=f['OS/2'].sCapHeight
def kata(x,y,tinggi,sp=.16):       # kiri, garis dasar, tinggi huruf besar -> path, lebar
    s=tinggi/CAP;p=SVGPathPen(G,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.'));x0=x
    for i,c in enumerate('ZENTRA'):g=G[C[ord(c)]];g.draw(TransformPen(p,(s,0,0,-s,x,y)));x+=g.width*s+(sp*U*s if i<5 else 0)
    return p.getCommands(),x-x0
DAUN='M9 0C16-15 37-15 46 0 37 15 16 15 9 0Z'
def lambang(x,y,r,w,t):return f'<g transform="translate({x} {y}) scale({r/46:.4f})"><g fill="{w}">'+''.join(f'<path d="{DAUN}" transform="rotate({a})"/>' for a in(45,135,225,315))+f'</g><circle r="4.6" fill="{t}"/></g>'
def svg(w,h,isi,bg=''):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="ZENTRA">{bg}{isi}</svg>'
GELAP,TERANG,EMAS='#12222b','#fff6e8','#e39a45';o={}
for n,w in(('gelap',GELAP),('terang',TERANG)):
    o['zentra-lambang-'+n]=(svg(400,400,lambang(200,200,235,w,EMAS)),1024)
    d,l=kata(340,200,100);o['zentra-mendatar-'+n]=(svg(340+l+50,300,lambang(170,150,140,w,EMAS)+f'<path fill="{w}" d="{d}"/>'),2400)
    d,l=kata(0,0,90);W=l+140;o['zentra-susun-'+n]=(svg(W,560,lambang(W/2,200,185,w,EMAS)+f'<path fill="{w}" transform="translate({W/2-l/2:.1f} 490)" d="{d}"/>'),1600)
o['zentra-ikon']=(svg(512,512,lambang(256,256,205,TERANG,EMAS),f'<rect width="512" height="512" rx="114" fill="{GELAP}"/>'),1024)
with P() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page()
    for n,(s,w) in o.items():
        open(f'logo/{n}.svg','w',encoding='utf8').write(s);vb=[float(v) for v in s.split('viewBox="')[1].split('"')[0].split()];h=round(w*vb[3]/vb[2]);g.set_viewport_size(dict(width=w,height=h))
        g.set_content(f'<style>*{{margin:0}}svg{{display:block;width:{w}px;height:{h}px}}</style>'+s);g.screenshot(path=f'logo/{n}.png',omit_background=True)
    k=lambda n,c:f'<div style="background:{c};display:grid;place-items:center;height:330px">{o[n][0].replace("<svg","<svg style=max-width:80%;height:230px")}</div>'
    g.set_viewport_size(dict(width=1500,height=660));g.set_content('<style>*{margin:0}body{display:grid;grid-template-columns:2fr 1fr 1fr}</style>'+k('zentra-mendatar-gelap','#f6f8f8')+k('zentra-susun-gelap','#f6f8f8')+k('zentra-lambang-gelap','#f6f8f8')+k('zentra-mendatar-terang','#12222b')+k('zentra-susun-terang','#12222b')+k('zentra-ikon','#dfe6e6'));g.screenshot(path='logo/pratinjau.png')
