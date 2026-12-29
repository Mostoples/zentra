"""presentasi/naskah.json -> Naskah-Presentasi-7-Menit.docx"""
import json
from docx import Document
from docx.shared import Pt,Inches,RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement as OE
N=json.load(open('presentasi/naskah.json',encoding='utf8'));B=json.load(open('etno/stats.json',encoding='utf8'));J=f"{B['total']:,}".replace(',','.') if len(B['per'])==13 else 'ratusan'
D=Document();s=D.sections[0];s.page_width,s.page_height=Inches(8.27),Inches(11.69);s.left_margin=s.right_margin=s.top_margin=s.bottom_margin=Inches(1)
for n in('Normal','Title','Heading 1'):
    f=D.styles[n].font;f.name='Times New Roman';f.color.rgb=RGBColor(0,0,0);r=D.styles[n].element.get_or_add_rPr().get_or_add_rFonts();[r.set(qn('w:'+a),'Times New Roman') for a in('ascii','hAnsi','eastAsia','cs')];[r.attrib.pop(qn('w:'+a),None) for a in('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme')]
D.styles['Normal'].font.size=Pt(12);D.styles['Title'].font.size=Pt(18);D.styles['Heading 1'].font.size=Pt(14)
mm=lambda t:f'{t//60}.{t%60:02d}'
D.add_heading('Naskah Presentasi ZENTRA',0);D.add_paragraph('Durasi 7 menit, 6 pembicara, 13 slide. Baca dengan tempo santai, sekitar 90 sampai 100 kata per menit. Waktu di bawah sudah termasuk pergantian slide dan pembicara.')
A=json.load(open('presentasi/tim.json',encoding='utf8'))
D.paragraphs[-1].insert_paragraph_before(A['institusi'])
P={}
for x in N:P.setdefault(x['p'],[]).append(x)
t=D.add_table(1,4);H=('Pembicara','Slide','Waktu','Durasi')
def cell(c,v,b=0):c.text='';r=c.paragraphs[0].add_run(v);r.bold=bool(b);c.paragraphs[0].paragraph_format.space_after=Pt(2)
[cell(t.rows[0].cells[i],h,1) for i,h in enumerate(H)];T=0
for p,L in P.items():
    d=sum(x['d'] for x in L);c=t.add_row().cells;cell(c[0],f"{p}. {A['anggota'][p-1]}");cell(c[1],', '.join(f"{x['s']}" for x in L));cell(c[2],f'{mm(T)} sampai {mm(T+d)}');cell(c[3],f'{d} detik');T+=d
for i,r in enumerate(t.rows):
    for c in r.cells:
        b=OE('w:tcBorders')
        for side,z in ([('top',12),('bottom',6)] if i==0 else [('bottom',12)] if i==len(t.rows)-1 else []):e=OE('w:'+side);[e.set(qn('w:'+a),v) for a,v in(('val','single'),('sz',str(z)),('space','0'),('color','000000'))];b.append(e)
        c._tc.get_or_add_tcPr().append(b)
for r in t.rows:
    for c,wd in zip(r.cells,(3.1,1.1,1.3,.8)):c.width=Inches(wd)
D.add_paragraph();T=0;last=0
for x in N:
    if x['p']!=last:D.add_heading(f"Pembicara {x['p']}: {A['anggota'][x['p']-1]}",1);last=x['p']
    p=D.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(2);p.add_run(f"Slide {x['s']}. {x['j']}").bold=True;p.add_run(f"  ({mm(T)} sampai {mm(T+x['d'])}, {x['d']} detik)").italic=True;T+=x['d']
    q=D.add_paragraph('“'+x['t'].replace('{N}',J)+'”');q.paragraph_format.line_spacing=1.3;q.paragraph_format.space_after=Pt(10);q.paragraph_format.keep_together=True
D.add_heading('Kemungkinan pertanyaan juri',1)
for a,b in (('Apakah jamnya sudah jadi?','Belum. Jam masih model digital. Yang sudah berfungsi adalah aplikasi, game, pustaka budaya, dan algoritma.'),('Apakah hasil 79% itu akurasi klinis?','Bukan. Itu sensitivitas pada simulasi pengguna virtual. Uji dengan manusia menunggu persetujuan etik.'),('Bagaimana menghindari stereotip suku?','Sistem tidak pernah menebak suku. Pengguna memilih sendiri, bebas berganti, dan setiap entri punya sumber. Peninjauan oleh pemangku adat ada di iterasi berikutnya.'),('Mengapa memakai Agile?','Karena kebutuhan pengguna dan makna budaya perlu diperiksa berulang. Setiap putaran menghasilkan sesuatu yang bisa diuji.')):
    p=D.add_paragraph();p.paragraph_format.space_after=Pt(0);p.paragraph_format.keep_with_next=True;p.add_run(a).bold=True;D.add_paragraph(b)
D.save('presentasi/Naskah-Presentasi-7-Menit.docx');print('naskah',mm(T))
