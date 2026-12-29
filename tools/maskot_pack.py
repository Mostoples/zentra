"""Frame Tara -> atlas web (public/assets/tara/<budaya>.webp) dan sprite firmware (perangkat/zentra_teman/tara.h).
python tools/maskot_pack.py [budaya...] ; sprite firmware dibuat bila argumen memuat fw (budaya pertama)."""
import sys,glob,os
from PIL import Image
A=[a for a in sys.argv[1:] if a!='fw'] or [os.path.basename(d) for d in glob.glob('assets-src/maskot/*')];O='public/assets/tara';os.makedirs(O,exist_ok=True)
U=[f'diam{i:02d}' for i in range(12)]+[f'simak{i:02d}' for i in range(8)]+[f'pikir{i:02d}' for i in range(12)]+[f'bicara{i:02d}_{b}' for i in range(8) for b in(0,4,10)]+[f'napas{i:02d}' for i in range(12)]
buka=lambda e,n:Image.open(f'assets-src/maskot/{e}/{n}.png').convert('RGBA').crop((30,8,390,368))
for e in A:
    if not all(os.path.exists(f'assets-src/maskot/{e}/{n}.png') for n in U):print('belum lengkap',e);continue
    S=Image.new('RGBA',(10*300,7*300),(0,0,0,0))
    for k,n in enumerate(U):S.paste(buka(e,n).resize((300,300),3),(k%10*300,k//10*300))
    S.save(f'{O}/{e}.webp',quality=80,alpha_quality=92,method=5);p=Image.open(f'assets-src/maskot/{e}/penuh00.png').convert('RGBA');p=p.crop(p.getbbox());p.thumbnail((900,900),3);p.save(f'{O}/{e}-penuh.webp',quality=86,method=6);print(e,os.path.getsize(f'{O}/{e}.webp')//1024,'KB',p.size)
if 'fw' in sys.argv:
    P=140;N=[f'diam{i:02d}' for i in(0,2,4,6,7,10)]+[f'simak{i:02d}' for i in(0,2,4,6)]+[f'pikir{i:02d}' for i in(0,3,6,9)]+[f'bicara{i:02d}_{b}' for i in(0,2,4,6) for b in(0,4,10)]+[f'napas{i:02d}' for i in(0,2,4,6,9,11)]
    F=[]
    for n in N:x=buka(A[0],n).resize((P,P),3);d=Image.new('RGBA',(P,P),(0,4,8,255));d.alpha_composite(x);F.append(d.convert('RGB'))
    S=Image.new('RGB',(P,P*len(F)));[S.paste(f,(0,P*i)) for i,f in enumerate(F)];q=S.quantize(127,dither=0);pal=q.getpalette()[:381];pal+=[0]*(381-len(pal));w=[(pal[i]>>3)<<11|(pal[i+1]>>2)<<5|pal[i+2]>>3 for i in range(0,381,3)];px=q.tobytes();bg=px[0];w[bg]=0x0021
    # RLE: 0..127 satu piksel; 128+n lalu nilai = n+2 piksel sama
    out=[];off=[]
    for k in range(len(F)):
        off.append(len(out));b=px[k*P*P:(k+1)*P*P];i=0
        while i<len(b):
            j=i
            while j<len(b) and b[j]==b[i] and j-i<129:j+=1
            if j-i>1:out+=[126+j-i,b[i]]
            else:out.append(b[i])
            i=j
    arr=lambda t,n,v:f'const {t} {n}[] PROGMEM = {{\n'+',\n'.join(','.join(map(str,v[i:i+60])) for i in range(0,len(v),60))+'};\n'
    open('perangkat/zentra_teman/tara.h','w').write(f'// dibuat oleh tools/maskot_pack.py {A[0]} fw. Urutan: diam 6, simak 4, pikir 4, bicara 4x3 bukaan mulut, napas 6\n#pragma once\n#include <Arduino.h>\n#define TARA {P}\n'+arr('uint16_t','taraPal',w)+arr('uint32_t','taraOff',off)+arr('uint8_t','taraPx',out));print('firmware',len(F),'frame',len(out)//1024,'KB')
