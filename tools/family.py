"""Barisan 13 jam -> assets-src/still/keluarga.png, public/media/keluarga.webp, dan hero-<id>.png utk PPT"""
from PIL import Image
ID='jawa bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani'.split();O=[]
for i in ID:
    m=Image.open(f'assets-src/render/hero{"" if i=="jawa" else "-"+i}.png').convert('RGBA');m=m.crop(m.getbbox());m=m.resize((round(m.width*560/m.height),560),3);O.append(m)
w=O[0].width;g=40;W=7*w+6*g;S=Image.new('RGBA',(W,560*2+50),(0,0,0,0))
for k,m in enumerate(O):
    r=k//7;n=7 if r==0 else 6;x=(W-(n*w+(n-1)*g))//2+(k%7)*(w+g);S.alpha_composite(m,(x,r*610))
P=Image.new('RGBA',S.size,(255,255,255,255));P.alpha_composite(S);P.convert('RGB').save('assets-src/still/keluarga.png');S.save('assets-src/still/keluarga-alpha.png');T=S.copy();T.thumbnail((2400,2400),3);T.save('public/media/keluarga.webp',quality=86);print(S.size,T.size)
