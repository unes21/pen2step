"""Figures regenerated with the corrected ground truth (release after v2.0.1)."""
import sys,json
sys.argv=['x','none']
src=open('/home/claude/pilot/make_figs.py').read().split("which=sys.argv[1]")[0]
exec(src)
GT=W/'gt_final'; GT.mkdir(exist_ok=True)
man={}
for sp in ('benchmark/real','benchmark/case_study'):
    for l in open(R/sp/'manifest.jsonl'):
        m=json.loads(l); man[m['id']]=m; p=GT/f"{m['id']}.step"
        ns={}; exec(m['code'],ns); cq.exporters.export(ns['result'],str(p))
F=json.load(open(P/'v3/final_v3.json')); S1=json.load(open(P/'v3/api_scores.json'))['per_sheet']; L=json.load(open(P/'v3/loop_scores.json'))['per_sheet']
ref=json.load(open(P/'v3/cc_merged_scores.json'))['per_sheet']
dev=F['sets']['dev']; U=F['sets']['devU']
FAM={'real_09':'tray','real_13':'bushing','real_14':'notched cylinder','real_16':'grooved disc','real_17':'collared cone'}
# Figure 1
cw,ch=300,230; cols=3; rows=(len(dev)+cols-1)//cols; bw=cw*2+30; Hh=30
img=Image.new('RGB',(bw*cols,(ch+Hh+14)*rows+10),'white'); d=ImageDraw.Draw(img)
for n,i in enumerate(dev):
    r,c=divmod(n,cols); x=c*bw+10; y=r*(ch+Hh+14)+6
    fam=FAM.get(i,man[i]['family'].replace('_',' ')); d.text((x+4,y+4),f"{i[-2:]}  {fam}  ({'D' if man[i]['has_dims'] else 'U'})",fill='black',font=FB(16))
    img.paste(sketch(img_of[i],cw,ch),(x,y+Hh)); img.paste(iso(GT/f'{i}.step',cw,ch),(x+cw,y+Hh)); d.rectangle([x,y+Hh,x+2*cw,y+Hh+ch],outline=(190,190,190))
img.save(P/'figs/fig1_dev_sheets_v3.png'); print('fig1',img.size)
# Figure 2
cw,ch=230,200; cols=4; rows=(len(dev)+cols-1)//cols; bw=cw*2+10
img=Image.new('RGB',(bw*cols,(ch+30)*rows+6),'white'); d=ImageDraw.Draw(img)
for n,i in enumerate(dev):
    r,c=divmod(n,cols); x=c*bw+4; y=r*(ch+30)+4
    ok=ref[i]['strict']; d.text((x+50,y+4),f"{i}  GT",fill='black',font=FB(14)); d.text((x+cw+30,y+4),f"model  F = {ref[i]['F']['released']['F_al_sn']:.2f}" if ok else "model",fill='black',font=FB(14))
    img.paste(iso(GT/f'{i}.step',cw,ch),(x,y+26)); img.paste(iso(W/f'cadcoder/{i}.step' if ok else None,cw,ch),(x+cw,y+26))
img.save(P/'figs/fig2_dev_cadcoder_v3.png'); print('fig2',img.size)
# Figure 5
BEST='claude-fable-5-2'; ch=210; ws=[250,210,210]; lw=62; Hh=34; half=(len(U)+1)//2; bw=lw+sum(ws)
img=Image.new('RGB',(bw*2+20,Hh+ch*half),'white'); d=ImageDraw.Draw(img)
for b in range(2):
    x=b*(bw+20)+lw
    for hd,w in zip(['Hand sketch','Ground truth','Claude Fable 5.2, run 1'],ws): d.text((x+6,8),hd,fill='black',font=FB(14)); x+=w
for n,i in enumerate(U):
    b,r=divmod(n,half); y=Hh+r*ch; x0=b*(bw+20)
    d.line([(x0,y),(x0+bw,y)],fill=(200,200,200)); d.text((x0+4,y+ch//2-8),i.replace('real_','r'),fill='black',font=FB(14)); x=x0+lw
    for (im,cap),w in zip([(sketch(img_of[i],ws[0],ch),''),(iso(GT/f'{i}.step',ws[1],ch),''),(iso(W/f'{BEST}_adapted/{i}.step',ws[2],ch),f"F = {S1[BEST][i]['F_sn']:.2f}")],ws):
        img.paste(im,(x,y))
        if cap: d.text((x+6,y+ch-22),cap,fill='black',font=FT(14))
        x+=w
img.save(P/'figs/fig5_undimensioned_v3.png'); print('fig5',img.size)
# Figure 6
ex=[('claude-opus-5-5','real_06'),('claude-opus-5-5','real_16'),('claude-fable-5-2','real_15')]; nm={'claude-opus-5-5':'Opus 5.5','claude-fable-5-2':'Fable 5.2'}
ws=[330,260,260,260]; ch=240; lw=100; Hh=34
img=Image.new('RGB',(lw+sum(ws),Hh+ch*3),'white'); d=ImageDraw.Draw(img); x=lw
for hd,w in zip(['Hand sketch','Ground truth','Single pass','After three rounds'],ws): d.text((x+8,8),hd,fill='black',font=FB(15)); x+=w
for r,(m,i) in enumerate(ex):
    y=Hh+r*ch; d.line([(0,y),(img.width,y)],fill=(200,200,200)); d.text((6,y+ch//2-18),i,fill='black',font=FB(14)); d.text((6,y+ch//2+2),nm[m],fill='black',font=FT(13)); x=lw
    for (im,cap),w in zip([(sketch(img_of[i],ws[0],ch),''),(iso(GT/f'{i}.step',ws[1],ch),''),(iso(W/f'loop_{m}/it0/{i}.step',ws[2],ch),f"F = {S1[m][i]['F_sn']:.2f}"),(iso(W/f'loop_{m}/it3/{i}.step',ws[3],ch),f"F = {L[m][i]['F_sn']:.2f}")],ws):
        img.paste(im,(x,y))
        if cap: d.text((x+8,y+ch-22),cap,fill='black',font=FT(14))
        x+=w
img.save(P/'figs/fig6_loop_examples_v3.png'); print('fig6',img.size)
