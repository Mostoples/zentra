"""python tools/kisi.py keluaran.png kolom lebar berkas..."""
import sys
from PIL import Image
o,c,w,*F=sys.argv[1:];c=int(c);w=int(w);I=[Image.open(f).convert('RGB') for f in F];I=[i.resize((w,round(i.height*w/i.width)),3) for i in I];h=max(i.height for i in I);S=Image.new('RGB',(c*(w+6),-(-len(I)//c)*(h+6)),'#777')
for k,i in enumerate(I):S.paste(i,(k%c*(w+6),k//c*(h+6)))
S.save(o)
