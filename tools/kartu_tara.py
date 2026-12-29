"""Kartu beranda public/media/w-tara.jpg (1000x860, setara w-app.jpg). Jalankan dari akar proyek."""
from PIL import Image,ImageDraw,ImageFilter
W,H=1000,860
i=Image.open('assets-src/still/gate.jpg').convert('RGB');k=max(W/i.width,H/i.height)
i=i.resize((round(i.width*k)+1,round(i.height*k)+1),3);x=(i.width-W)//2;y=(i.height-H)//2
S=i.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(12)).convert('RGBA')
# (budaya, titik tengah x, tinggi, y kaki), dari belakang ke depan
for b,cx,h,kaki in [('bugis',88,440,550),('sunda',908,440,550),('melayu',272,570,645),('batak',752,570,645),('jawa',522,720,745)]:
    t=Image.open(f'public/assets/tara/{b}-penuh.webp').convert('RGBA');t=t.resize((round(t.width*h/t.height),h),3)
    x,y=cx-t.width//2,kaki-h
    n=Image.new('RGBA',S.size,(9,24,32,0));d=ImageDraw.Draw(n)
    d.ellipse((cx-t.width*.36,kaki-34,cx+t.width*.36,kaki+16),fill=(9,24,32,130));S.alpha_composite(n.filter(ImageFilter.GaussianBlur(16)))
    n=Image.new('RGBA',S.size,(9,24,32,0));n.paste((9,24,32,85),(x,y+14),t.getchannel('A'));S.alpha_composite(n.filter(ImageFilter.GaussianBlur(20)))
    n=Image.new('RGBA',S.size,(0,0,0,0));n.paste(t,(x,y));S.alpha_composite(n)
S.convert('RGB').save('public/media/w-tara.jpg',quality=86)
