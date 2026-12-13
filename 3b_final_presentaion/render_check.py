from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'build/python_deps'))
import pymupdf as fitz
from PIL import Image,ImageDraw
p=fitz.open(HERE/'build/final_presentation.pdf')
outdir=HERE/'build/render';outdir.mkdir(exist_ok=True)
thumbs=[]
for i,page in enumerate(p):
    page.get_pixmap(matrix=fitz.Matrix(2.7,2.7)).save(outdir/f'slide-{i+1:02}.png')
    im=Image.open(outdir/f'slide-{i+1:02}.png').convert('RGB');im.thumbnail((440,330));thumbs.append(im)
out=Image.new('RGB',(440*2,355*5),'#eee');d=ImageDraw.Draw(out)
for i,im in enumerate(thumbs):
    x=i%2*440;y=i//2*355;out.paste(im,(x,y));d.text((x+10,y+330),str(i+1),fill='black')
out.save(outdir/'contact.png')
print('Pages:',len(p),'Size:',p[0].rect)
for i,page in enumerate(p):
    for b in page.get_text('blocks'):
        if b[0]<0 or b[1]<0 or b[2]>page.rect.width+.5 or b[3]>page.rect.height+.5:print('OUTSIDE',i+1,b)
(HERE/'build/slide_text.txt').write_text('\n\n'.join(f'SLIDE {i+1}\n{page.get_text()}' for i,page in enumerate(p)))
