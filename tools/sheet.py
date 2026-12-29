# contact sheet: sheet.py out.jpg lebar kolom gambar...
import sys,math
from PIL import Image
o,w,c,*f=sys.argv[1:];w=int(w);c=int(c);I=[Image.open(x).convert('RGB') for x in f];I=[i.resize((w,round(i.height*w/i.width))) for i in I];h=max(i.height for i in I);S=Image.new('RGB',(w*c+6*(c-1),(h+6)*math.ceil(len(I)/c)))
for k,i in enumerate(I):S.paste(i,((k%c)*(w+6),(k//c)*(h+6)))
S.save(o,quality=88)
