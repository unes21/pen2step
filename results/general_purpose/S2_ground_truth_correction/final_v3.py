"""Final numbers after the ground-truth correction of five development sheets (real_09, 13, 14, 16, 17)."""
import json,sys
import numpy as np
from scipy.stats import wilcoxon, binomtest
sys.path.insert(0,'/home/claude/unes21/pen2step')
from src.stats import boot, wilson
P='/home/claude/pilot/'; CH=['real_09','real_13','real_14','real_16','real_17']
pub=json.load(open('/home/claude/unes21/pen2step/results/official_cadcoder/score/scores.json'))
new=json.load(open(P+'v3/cc_final2/scores.json'))
ref={i:(new['per_sheet'][i] if i in CH else pub['per_sheet'][i]) for i in pub['per_sheet']}
for i in CH:
    for k in ('strict','official','runs','tokens'): assert new['per_sheet'][i][k]==pub['per_sheet'][i][k]
    assert new['per_sheet'][i]['valid']==pub['per_sheet'][i]['valid']
ids=sorted(ref,key=lambda i:(not i.startswith('real'),i)); dev=[i for i in ids if i.startswith('real')]; cs=[i for i in ids if i.startswith('cs')]
def wil(x,y):
    x,y=np.array(x),np.array(y); nz=int(np.sum(x!=y))
    return (float(wilcoxon(x,y,zero_method='wilcox',method='exact').pvalue) if nz else 1.0),nz
names=["released","rescale100","shell","shell_typed","constant_box","gt_bbox"]
CC={}
for tag,sel in (("development",dev),("case_study",cs),("all",ids)):
    d={"n":len(sel),"strict":sum(ref[i]['strict'] for i in sel),"valid":{c:sum(ref[i]['valid'][c] for i in sel) for c in ref[sel[0]]['valid']}}
    for n in names:
        for key in ("F_al","F_al_sn"):
            v=[ref[i]['F'][n][key] for i in sel]; d[f"{n}_{key}"]=float(np.mean(v)); d[f"{n}_{key}_ci"]=[float(x) for x in boot(np.array(v))]
    for n in ("released","rescale100","shell","shell_typed"):
        key="F_al_sn" if n=="released" else "F_al"
        for box in ("constant_box","gt_bbox"):
            x=[ref[i]['F'][n][key] for i in sel]; y=[ref[i]['F'][box][key] for i in sel]; p,nz=wil(x,y)
            d[f"{n}_vs_{box}"]={"model_above":sum(a>b for a,b in zip(x,y)),"p":p,"n_nonzero":nz}
    for a_,b_,key in (("shell_typed","shell","F_al"),("shell","rescale100","F_al_sn"),("shell","released","F_al_sn")):
        p,nz=wil([ref[i]['F'][a_][key] for i in sel],[ref[i]['F'][b_][key] for i in sel]); d[f"{a_}_vs_{b_}_{key}"]={"p":p,"n_nonzero":nz}
    fl=[ref[i]['flat_ratio'] for i in sel if ref[i]['strict']]
    d["flat_below_5pct"]=sum(r<0.05 for r in fl); d["median_flat_ratio"]=float(np.median(fl)); d["gt_flat_below_5pct"]=sum(ref[i]['gt_flat_ratio']<0.05 for i in sel)
    d["median_gt_flat_ratio"]=float(np.median([ref[i]['gt_flat_ratio'] for i in sel])); d["ceiling_mean"]=float(np.mean([ref[i]['ceiling'] for i in sel]))
    CC[tag]=d
json.dump({"per_sheet":ref,"sets":CC},open(P+'v3/cc_merged_scores.json','w'),indent=1)
# general-purpose models
base={i:{"cc_sn":ref[i]['F']['released']['F_al_sn'],"cc_typed_al":ref[i]['F']['shell_typed']['F_al'],"const_sn":ref[i]['F']['constant_box']['F_al_sn'],"const_al":ref[i]['F']['constant_box']['F_al'],
         "gtbox_sn":ref[i]['F']['gt_bbox']['F_al_sn'],"gtbox_al":ref[i]['F']['gt_bbox']['F_al'],"ceiling":ref[i]['ceiling']} for i in ids}
S={}
for s in ('api','api_rep2','api_rep3','ext1','ext2','ext3','loop'):
    O=json.load(open(P+f'{s}_scores.json')); C14=json.load(open(P+f'v3/{s}_changed.json')); V=json.load(open(P+f'v3/{s}_scores.json'))
    for n in O['per_sheet']:
        for i in ('real_09','real_13','real_16','real_17'): O['per_sheet'][n][i].update({k:V['per_sheet'][n][i][k] for k in ('F_al','F_sn')})
        O['per_sheet'][n]['real_14'].update(C14[n]['real_14'])
    O['baselines']=base; O.pop('summary',None); json.dump(O,open(P+f'v3/{s}_scores.json','w'),indent=1); S[s]=O
hd=S['api']['per_sheet']['claude-opus-5-5']; D=[i for i in dev if hd[i]['has_dims']]; U=[i for i in dev if not hd[i]['has_dims']]
G=[(('api','api_rep2','api_rep3'),m) for m in ('claude-opus-5-5','claude-fable-5-2','claude-sonnet-5-5','claude-haiku-5-5')]+[(('ext1','ext2','ext3'),m) for m in ('gpt-6.2-astra','gpt-6.2-sol','gemini-4-argon','gemini-3.8-flash')]
out={"models":{},"per_sheet":{},"cadcoder_sets":CC,"sets":{"dev":dev,"devD":D,"devU":U,"case":cs}}
for reps,m in G:
    ps=[S[r]['per_sheet'][m] for r in reps]
    mean=lambda sel,k: np.array([np.mean([p[i][k] for p in ps]) for i in sel])
    e={"valid":sum(p[i]['strict'] for p in ps for i in ids)}
    for tag,sel,k,bk in (("dev_sn",dev,'F_sn',('cc_sn','const_sn','gtbox_sn')),("devD_sn",D,'F_sn',('gtbox_sn',)),("devD_al",D,'F_al',('cc_typed_al','const_al','gtbox_al')),
                         ("devU_sn",U,'F_sn',('cc_sn','const_sn','gtbox_sn')),("case_sn",cs,'F_sn',()),("case_al",cs,'F_al',('cc_typed_al','const_al','gtbox_al'))):
        a=mean(sel,k); t={"mean":float(a.mean()),"ci":[float(x) for x in boot(a)],"per_run":[float(np.mean([p[i][k] for i in sel])) for p in ps]}
        for b in bk:
            y=np.array([base[i][b] for i in sel]); p,nz=wil(a,y); t[b]={"baseline":float(y.mean()),"above":int((a>y).sum()),"n":len(sel),"p":p}
        e[tag]=t
    out["models"][m]=e
    for i in ids: out["per_sheet"].setdefault(i,{"dims":bool(hd[i]['has_dims']),"gtbox_sn":base[i]['gtbox_sn'],"gtbox_al":base[i]['gtbox_al'],"cc_sn":base[i]['cc_sn'] if ref[i]['strict'] else None})[m]={"F_sn":float(mean([i],'F_sn')[0]),"F_al":float(mean([i],'F_al')[0]),"valid":sum(p[i]['strict'] for p in ps)}
for i in ids:
    v=[out['per_sheet'][i][m]['F_sn'] for _,m in G]; out['per_sheet'][i]['spread']=max(v)-min(v); out['per_sheet'][i]['mean8']=float(np.mean(v))
lo={}
for m in ('claude-opus-5-5','claude-fable-5-2'):
    L=S['loop']['per_sheet'][m]; s1=S['api']['per_sheet'][m]; d={}
    for tag,sel,k in (("dev_sn",dev,'F_sn'),("case_al",cs,'F_al'),("all_sn",ids,'F_sn')):
        a=np.array([L[i][k] for i in sel]); b=np.array([s1[i][k] for i in sel]); p,nz=wil(a,b)
        d[tag]={"single":float(b.mean()),"loop":float(a.mean()),"loop_ci":[float(x) for x in boot(a)],"improved":int((a>b+1e-9).sum()),"worse":int((a<b-1e-9).sum()),"p":p,"n_nonzero":nz}
    d["per_sheet"]={i:[s1[i]['F_sn'],L[i]['F_sn']] for i in ids if abs(s1[i]['F_sn']-L[i]['F_sn'])>1e-9}
    lo[m]=d
out["loop"]=lo
json.dump(out,open(P+'v3/final_v3.json','w'),indent=1)
f=lambda x:f"{x:.3f}"
print("CC dev:",{k:(f(v) if isinstance(v,float) else v) for k,v in CC['development'].items() if not k.endswith('_ci') and not isinstance(v,list)})
for k in ('released_F_al_sn_ci','rescale100_F_al_ci','rescale100_F_al_sn_ci','shell_F_al_ci','shell_F_al_sn_ci','shell_typed_F_al_ci','shell_typed_F_al_sn_ci'): print(k,[f(x) for x in CC['development'][k]])
print("\nmodel valid | dev_sn [ci] | devD_sn | devD_al | devU_sn")
for _,m in G:
    e=out['models'][m]; print(f"{m:18s} {e['valid']} | {f(e['dev_sn']['mean'])} [{f(e['dev_sn']['ci'][0])}, {f(e['dev_sn']['ci'][1])}] | {f(e['devD_sn']['mean'])} | {f(e['devD_al']['mean'])} | {f(e['devU_sn']['mean'])}")
    print("     dev vs cc",e['dev_sn']['cc_sn']['above'],f"{e['dev_sn']['cc_sn']['p']:.2g}","const",e['dev_sn']['const_sn']['above'],f"{e['dev_sn']['const_sn']['p']:.2g}","gtbox",e['dev_sn']['gtbox_sn']['above'],f"{e['dev_sn']['gtbox_sn']['p']:.2g}",
          "| U vs const",e['devU_sn']['const_sn']['above'],f"{e['devU_sn']['const_sn']['p']:.2g}","gtbox",e['devU_sn']['gtbox_sn']['above'],f"{e['devU_sn']['gtbox_sn']['p']:.2g}","| D sn vs gtbox",e['devD_sn']['gtbox_sn']['above'],f"{e['devD_sn']['gtbox_sn']['p']:.2g}","D al vs gtbox",e['devD_al']['gtbox_al']['above'],f"{e['devD_al']['gtbox_al']['p']:.2g}","cc_typed",e['devD_al']['cc_typed_al']['above'])
bm=lambda sel,k: f(np.mean([base[i][k] for i in sel]))
print("baselines dev: const_sn",bm(dev,'const_sn'),"gtbox_sn",bm(dev,'gtbox_sn'),"| D: const_sn",bm(D,'const_sn'),"const_al",bm(D,'const_al'),"gtbox_sn",bm(D,'gtbox_sn'),"gtbox_al",bm(D,'gtbox_al'),"cc_sn",bm(D,'cc_sn'),"cc_typed_al",bm(D,'cc_typed_al'),"| U: const_sn",bm(U,'const_sn'),"gtbox_sn",bm(U,'gtbox_sn'),"cc_sn",bm(U,'cc_sn'))
print("cc typed sn: D",f(np.mean([ref[i]['F']['shell_typed']['F_al_sn'] for i in D])),"U",f(np.mean([ref[i]['F']['shell_typed']['F_al_sn'] for i in U])))
print("\nper sheet (opus fable sonnet haiku astra sol argon flash | gtbox cc | spread)")
for i in dev: 
    r=out['per_sheet'][i]; print(i,'D' if r['dims'] else 'U',' '.join(f"{r[m]['F_sn']:.2f}" for _,m in G),'|',f"{r['gtbox_sn']:.2f}",'-' if r['cc_sn'] is None else f"{r['cc_sn']:.2f}",'|',f"{r['spread']:.2f}",'*' if i in CH else '')
print(json.dumps({m:{k:v for k,v in lo[m].items()} for m in lo},indent=0)[:2500])
