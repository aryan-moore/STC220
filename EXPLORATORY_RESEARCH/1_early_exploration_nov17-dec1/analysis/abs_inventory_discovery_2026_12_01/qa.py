"""Render the final six-page report and generate its visual QA contact sheet."""
import pymupdf
from PIL import Image as PI,ImageDraw
from common import *
def main():
    pdf=ROOT/'reports/pdf'/(NAME+'.pdf');d=pymupdf.open(pdf);qa=OUT/'qa';qa.mkdir(exist_ok=True)
    assert len(d)==6,('Expected six complete sections',len(d))
    pages=[]
    for i,p in enumerate(d):
        text=p.get_text();assert len(text)>600,('Orphan page',i+1)
        for b in p.get_text('blocks'):
            assert b[0]>=35 and b[2]<=577 and b[1]>=20 and b[3]<=775,(i+1,b[:4])
            if b[1]<740:assert b[3]<744,('Body near footer',i+1,b[:4])
        path=qa/f'page_{i+1:02d}.png';p.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4),alpha=False).save(path)
        pages.append(dict(page=i+1,text_characters=len(text),image=str(path.relative_to(ROOT))))
    sheet=PI.new('RGB',(1000,2010),'#dae2e7');dr=ImageDraw.Draw(sheet)
    for i in range(6):
        im=PI.open(qa/f'page_{i+1:02d}.png');im.thumbnail((480,625));x=10+i%2*500;y=30+i//2*670;sheet.paste(im,(x,y));dr.text((x,y-20),f'Page {i+1}',fill='black')
    sheet.save(qa/'contact_all.png')
    dump('report_visual_qa',dict(pdf=str(pdf),pdf_sha256=sha(pdf),pages=pages,page_count=len(d),all_pages_rendered=True,text_bounds_checked=True,visual_inspection_required=True))
    preserve();print(json.dumps(dict(pages=6,pdf_sha256=sha(pdf))),flush=True)
if __name__=='__main__':main()
