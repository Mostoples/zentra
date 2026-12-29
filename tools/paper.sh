# bangun paper lalu tampilkan jumlah halaman
set -e; cd "$(dirname "$0")/.."; python tools/paper.py "0.06 ms (Node.js, laptop)" "About 212 KB" && powershell -NoProfile -ExecutionPolicy Bypass -File tools/docx2pdf.ps1 "$(cygpath -w "$PWD/paper/ZENTRA-Full-Paper-Ethno-Wellness.docx")" "$(cygpath -w "$PWD/paper/ZENTRA-Full-Paper-Ethno-Wellness.pdf")"
python - <<'P'
import fitz,re
from PIL import Image
d=fitz.open('paper/ZENTRA-Full-Paper-Ethno-Wellness.pdf');print(len(d),'halaman')
for i,p in enumerate(d):
    b=[x for x in p.get_text('blocks') if x[1]<765];t=p.get_text();print(i+1,re.findall(r'^(CHAPTER \d|ABSTRACT|References|TABLE OF CONTENTS) *$',t,re.M),'terisi sampai',round(max(x[3] for x in b)) if b else 0,'/770')
I=[Image.frombytes('RGB',(q.width,q.height),q.samples) for q in (p.get_pixmap(dpi=60) for p in d)];w,h=I[0].size;S=Image.new('RGB',((w+6)*5,(h+6)*-(-len(I)//5)),'#888')
for k,x in enumerate(I):S.paste(x,((k%5)*(w+6),(k//5)*(h+6)))
S.save('assets-src/paper.jpg',quality=90)
P
