"""Render every report page and save contact sheets for visual inspection."""
import pymupdf
from PIL import Image,ImageOps,ImageDraw
from common import *

def main():
    pdf=ROOT/'reports/pdf'/(NAME+'.pdf');doc=pymupdf.open(pdf)
    qa=OUT/'qa';qa.mkdir(exist_ok=True)
    pages=[]
    for i,p in enumerate(doc):
        text=p.get_text();blocks=p.get_text('blocks')
        assert len(text)>500,('Orphan page',i+1,len(text))
        assert all(b[0]>=35 and b[1]>=20 and b[2]<=577 and b[3]<=775 for b in blocks),('Text outside printable boundary',i+1)
        path=qa/f'page_{i+1:02d}.png'
        p.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4),alpha=False).save(path)
        pages.append(dict(page=i+1,text_characters=len(text),image=str(path.relative_to(ROOT))))
    assert len(doc)==12,('Expected 12 complete report sections',len(doc))
    for start in [0,6]:
        sheet=Image.new('RGB',(1000,2010),'#dae2e7');draw=ImageDraw.Draw(sheet)
        for j in range(6):
            path=qa/f'page_{start+j+1:02d}.png'
            im=Image.open(path);im.thumbnail((480,625))
            x=10+(j%2)*500;y=30+(j//2)*670
            sheet.paste(im,(x,y));draw.text((x,y-20),f'Page {start+j+1}',fill='black')
        sheet.save(qa/f'contact_{start+1:02d}_{start+6:02d}.png')
    dump('report_visual_qa',dict(pdf=str(pdf),pdf_sha256=sha(pdf),page_count=len(doc),all_pages_rendered=True,text_bounds_checked=True,pages=pages,visual_inspection_required=True))
    preserve();print(json.dumps(dict(pages=len(doc),pdf_sha256=sha(pdf))),flush=True)
if __name__=='__main__':main()
