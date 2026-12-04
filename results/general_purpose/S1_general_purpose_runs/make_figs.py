"""Figures: case-study comparison grid, undimensioned development outputs, render-and-compare examples."""
import io, json, sys, os
from pathlib import Path
import cadquery as cq
from cadquery.occ_impl.exporters.svg import getSVG
import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageOps
R=Path('/home/claude/unes21/pen2step'); P=Path('/home/claude/pilot'); W=P/'work'
FT=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
FB=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
O,X,Z=(0,0,0),(1,0,0),(0,0,1)
def iso(step,w,h):
    if step is None or not os.path.exists(step):
        im=Image.new('RGB',(w,h),'white'); d=ImageDraw.Draw(im); d.text((w//2-70,h//2-8),'no valid solid',fill=(150,0,0),font=FT(16)); return im
    s=cq.importers.importStep(str(step)).val().rotate(O,Z,-45).rotate(O,X,-54.74)
    svg=getSVG(s,{"width":w,"height":h,"marginLeft":14,"marginTop":14,"showAxes":False,"projectionDir":(0,0,1),"strokeWidth":-1,"strokeColor":(0,0,0),"hiddenColor":(170,170,170),"showHidden":True})
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),background_color='white'))).convert('RGB').resize((w,h))
def sketch(path,w,h):
    im=ImageOps.exif_transpose(Image.open(path)).convert('RGB'); im.thumbnail((w-8,h-8)); c=Image.new('RGB',(w,h),'white'); c.paste(im,((w-im.width)//2,(h-im.height)//2)); return c
def grid(rows,heads,cw,ch,out,labelw=90):
    Hh=34; img=Image.new('RGB',(labelw+cw*len(heads),Hh+ch*len(rows)),'white'); d=ImageDraw.Draw(img)
    for k,hd in enumerate(heads): d.text((labelw+k*cw+8,8),hd,fill='black',font=FB(15))
    for r,(lab,cells) in enumerate(rows):
        y=Hh+r*ch; d.line([(0,y),(img.width,y)],fill=(200,200,200))
        d.text((6,y+ch//2-8),lab,fill='black',font=FB(14))
        for k,(im,cap) in enumerate(cells):
            img.paste(im,(labelw+k*cw,y))
            if cap: d.text((labelw+k*cw+8,y+ch-22),cap,fill=(0,0,0),font=FT(14))
    img.save(out); print(out,img.size)
A=json.load(open(P/'tables_v2.json')); S1=json.load(open(P/'api_scores.json'))['per_sheet']
ref=json.load(open(R/'results/official_cadcoder/score/scores.json'))['per_sheet']
cst=json.load(open(W/'cadcoder/status.json'))
BEST='claude-fable-5-2'
img_of={}
for sp in ('benchmark/real','benchmark/case_study'):
    for l in open(R/sp/'manifest.jsonl'):
        m=json.loads(l); img_of[m['id']]=R/sp/m['image_mv']
which=sys.argv[1]
if which=='fig4':
    rows=[]
    for i in A['sets']['case']:
        cc=str(W/f'cadcoder/{i}.step') if cst[i]['strict'] else None
        rows.append((i,[(sketch(img_of[i],430,230),''),(iso(W/f'gt/{i}.step',300,230),''),
                        (iso(cc,300,230),f"F = {ref[i]['F']['released']['F_al_sn']:.2f}" if cc else 'F = 0 (invalid)'),
                        (iso(W/f'{BEST}_adapted/{i}.step',300,230),f"F = {S1[BEST][i]['F_sn']:.2f}")]))
    for (lab,cells),cw in zip(rows,[0]*len(rows)): pass
    # uniform cell width: pad sketch column to 430, others 300 -> build manually
    Hh=34; ch=230; lw=70; ws=[430,300,300,300]; heads=['Hand sketch','Ground truth','CAD-Coder, as released','Claude Fable 5.2, run 1']
    img=Image.new('RGB',(lw+sum(ws),Hh+ch*len(rows)),'white'); d=ImageDraw.Draw(img); x=lw
    for hd,w in zip(heads,ws): d.text((x+8,8),hd,fill='black',font=FB(15)); x+=w
    for r,(lab,cells) in enumerate(rows):
        y=Hh+r*ch; d.line([(0,y),(img.width,y)],fill=(200,200,200)); d.text((6,y+ch//2-8),lab,fill='black',font=FB(14)); x=lw
        for (im,cap),w in zip(cells,ws):
            img.paste(im,(x,y))
            if cap: d.text((x+8,y+ch-22),cap,fill='black',font=FT(14))
            x+=w
    img.save(P/'figs/fig4_case_grid.png'); print(img.size)
elif which=='fig5':
    U=A['sets']['devU']; ch=210; ws=[250,210,210]; lw=62; Hh=34; half=(len(U)+1)//2; bw=lw+sum(ws)
    img=Image.new('RGB',(bw*2+20,Hh+ch*half),'white'); d=ImageDraw.Draw(img)
    for b in range(2):
        x=b*(bw+20)+lw
        for hd,w in zip(['Hand sketch','Ground truth','Claude Fable 5.2, run 1'],ws): d.text((x+6,8),hd,fill='black',font=FB(14)); x+=w
    for n,i in enumerate(U):
        b,r=divmod(n,half); y=Hh+r*ch; x0=b*(bw+20)
        d.line([(x0,y),(x0+bw,y)],fill=(200,200,200)); d.text((x0+4,y+ch//2-8),i.replace('real_','r'),fill='black',font=FB(14)); x=x0+lw
        cells=[(sketch(img_of[i],ws[0],ch),''),(iso(W/f'gt/{i}.step',ws[1],ch),''),(iso(W/f'{BEST}_adapted/{i}.step',ws[2],ch),f"F = {S1[BEST][i]['F_sn']:.2f}")]
        for (im,cap),w in zip(cells,ws):
            img.paste(im,(x,y))
            if cap: d.text((x+6,y+ch-22),cap,fill='black',font=FT(14))
            x+=w
    img.save(P/'figs/fig5_undimensioned.png'); print(img.size)
elif which=='fig6':
    L=json.load(open(P/'loop_scores.json'))['per_sheet']
    ex=[('claude-opus-5-5','real_06'),('claude-opus-5-5','real_16'),('claude-fable-5-2','real_15')]
    nm={'claude-opus-5-5':'Opus 5.5','claude-fable-5-2':'Fable 5.2'}
    rows=[]
    for m,i in ex:
        rows.append((f"{i}\n{nm[m]}",[(sketch(img_of[i],330,240),''),(iso(W/f'gt/{i}.step',260,240),''),
              (iso(W/f'loop_{m}/it0/{i}.step',260,240),f"F = {S1[m][i]['F_sn']:.2f}"),(iso(W/f'loop_{m}/it3/{i}.step',260,240),f"F = {L[m][i]['F_sn']:.2f}")]))
    Hh=34; ch=240; lw=100; ws=[330,260,260,260]; heads=['Hand sketch','Ground truth','Single pass','After three rounds']
    img=Image.new('RGB',(lw+sum(ws),Hh+ch*len(rows)),'white'); d=ImageDraw.Draw(img); x=lw
    for hd,w in zip(heads,ws): d.text((x+8,8),hd,fill='black',font=FB(15)); x+=w
    for r,(lab,cells) in enumerate(rows):
        y=Hh+r*ch; d.line([(0,y),(img.width,y)],fill=(200,200,200)); d.multiline_text((6,y+ch//2-18),lab,fill='black',font=FB(14)); x=lw
        for (im,cap),w in zip(cells,ws):
            img.paste(im,(x,y))
            if cap: d.text((x+8,y+ch-22),cap,fill='black',font=FT(14))
            x+=w
    img.save(P/'figs/fig6_loop_examples.png'); print(img.size)
