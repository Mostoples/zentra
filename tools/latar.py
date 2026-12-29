"""Buat aset layar firmware: bingkai wastra 13 budaya (dari src/layar.js) dan huruf DM Sans.
python tools/latar.py  (perlu node tools/serve.mjs) -> perangkat/zentra_teman/latar.h, huruf.h"""
import base64,io,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
D=Path('perangkat/zentra_teman');T=30;W,H=240,280
C5=lambda r,g,b:(r>>3)<<11|(g>>2)<<5|b>>3
arr=lambda t,n,v,k=24:f'const {t} {n}[] PROGMEM = {{\n'+',\n'.join(','.join(map(str,v[i:i+k])) for i in range(0,len(v),k))+'};\n'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page();g.goto('http://localhost:5055/teman/?solo&etno=jawa');g.wait_for_timeout(1200)
    L=g.evaluate('''[...document.querySelectorAll('#bd option')].map(o=>[o.value,LATAR(o.value)])''')
    WR=g.evaluate('''async()=>{const o={};for(const e of document.querySelectorAll('#bd option'))o[e.value]=WARNA(e.value).slice(0,2);return o}''');b.close()
o=['// dibuat oleh tools/latar.py. Bingkai 30 px di tepi layar: atas, bawah, kiri, kanan. Bagian tengah berwarna DASAR.\n#pragma once\n#include <Arduino.h>\n#define TEPI 30\n#define DASAR 0x0021\n'];R=[]
for id,u in L:
    i=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB');assert i.size==(W,H)
    q=i.quantize(64,dither=0);P=q.getpalette()[:192];P+=[0]*(192-len(P));o.append(arr('uint16_t','pal_'+id,[C5(*P[k:k+3]) for k in range(0,192,3)]))
    m=i.crop((T,T,W-T,H-T)).getcolors(9);assert m and len(m)==1,(id,m)
    v=[]
    for box in((0,0,W,T),(0,H-T,W,H),(0,T,T,H-T),(W-T,T,W,H-T)):v+=list(q.crop(box).getdata())
    o.append(arr('uint8_t','bing_'+id,v,60));a,c=[tuple(int(x[k:k+2],16) for k in(1,3,5)) for x in WR[id]];R.append(f'{{"{id}", pal_{id}, bing_{id}, {C5(*a)}, {C5(*c)}}}')
o.append('struct Budaya { const char *id; const uint16_t *pal; const uint8_t *bing; uint16_t w0, w1; };\nconst Budaya BUDAYA[] = {\n  '+',\n  '.join(R)+'};\n#define N_BUDAYA '+str(len(R))+'\n');(D/'latar.h').write_text(''.join(o))
# huruf: format GFXfont, 1 bit
f=TTFont('public/assets/fonts/dmsans.woff2');ax={a.axisTag:a.defaultValue for a in f['fvar'].axes};ax['wght']=500;f=instantiateVariableFont(f,ax);f.flavor=None;B=io.BytesIO();f.save(B)
def huruf(n,z,a,b):
    F=ImageFont.truetype(io.BytesIO(B.getvalue()),z);asc,_=F.getmetrics();bits=[];G=[];off=0
    for c in range(a,b+1):
        x0,y0,x1,y1=F.getbbox(chr(c),anchor='ls');w,h=max(0,x1-x0),max(0,y1-y0);im=Image.new('1',(max(w,1),max(h,1)));d=ImageDraw.Draw(im);d.fontmode='1';d.text((-x0,-y0),chr(c),1,F,anchor='ls');s=''.join('1' if im.getpixel((x,y)) else '0' for y in range(h) for x in range(w));s+='0'*(-len(s)%8);G.append(f'{{{off},{w},{h},{round(F.getlength(chr(c)))},{x0},{y0}}}');B8=[int(s[k:k+8],2) for k in range(0,len(s),8)];bits+=B8;off+=len(B8)
    return arr('uint8_t',n+'Bit',bits)+f'const GFXglyph {n}Gl[] PROGMEM = {{\n'+',\n'.join(G)+f'}};\nconst GFXfont {n} PROGMEM = {{(uint8_t *){n}Bit, (GFXglyph *){n}Gl, {a}, {b}, {round(z*1.18)}}};\n'
(D/'huruf.h').write_text('// dibuat oleh tools/latar.py dari DM Sans (SIL Open Font License)\n#pragma once\n#include <Arduino_GFX_Library.h>\n'+huruf('Kecil',15,32,126)+huruf('Sedang',17,32,126)+huruf('Besar',62,46,57)+huruf('Angka',34,48,57));print([(x.name,x.stat().st_size) for x in D.iterdir()])
