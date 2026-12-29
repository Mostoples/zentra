"""Ubah render suasana menjadi WebP: python tools/suasana_webp.py [folder]"""
import sys,glob,os
from PIL import Image
d=sys.argv[1] if len(sys.argv)>1 else 'assets-src/suasana/final';o='public/assets/suasana';os.makedirs(o,exist_ok=True);t=0
for f in glob.glob(d+'/*.png'):
    p=f'{o}/{os.path.basename(f)[:-4]}.webp'
    if os.path.exists(p) and os.path.getmtime(p)>os.path.getmtime(f): t+=os.path.getsize(p);continue
    try: Image.open(f).convert('RGB').resize((860,1290),Image.LANCZOS).save(p,quality=80,method=6);t+=os.path.getsize(p)
    except OSError: print('belum selesai',f)
print(len(os.listdir(o)),'gambar',t//1024,'KB')
