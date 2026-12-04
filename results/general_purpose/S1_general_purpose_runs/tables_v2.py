"""Table 5 (v2) and Appendix Table A2 inputs; size analysis on dimensioned development sheets."""
import json,sys,os
import numpy as np
sys.path.insert(0,'/home/claude/unes21/pen2step')
from src import metrics
from src.stats import boot
REPS=('api','api_rep2','api_rep3'); M=('claude-opus-5-5','claude-fable-5-2','claude-sonnet-5-5','claude-haiku-5-5')
runs=[json.load(open(f'{r}_scores.json')) for r in REPS]
ref=json.load(open('/home/claude/unes21/pen2step/results/official_cadcoder/score/scores.json'))['per_sheet']
ids=sorted(ref,key=lambda i:(not i.startswith('real'),i)); dev=[i for i in ids if i.startswith('real')]; cs=[i for i in ids if i.startswith('cs')]
hd=runs[0]['per_sheet'][M[0]]; D=[i for i in dev if hd[i]['has_dims']]; U=[i for i in dev if not hd[i]['has_dims']]
out={"sets":{"dev":dev,"devD":D,"devU":U,"case":cs},"models":{},"per_sheet":{}}
def m3(m,i,k): return float(np.mean([r['per_sheet'][m][i][k] for r in runs]))
for m in M:
    e={"valid":sum(r['per_sheet'][m][i]['strict'] for r in runs for i in ids)}
    for tag,sel,k in (("dev_sn",dev,'F_sn'),("devD_sn",D,'F_sn'),("devD_al",D,'F_al'),("devU_sn",U,'F_sn'),("case_sn",cs,'F_sn'),("case_al",cs,'F_al')):
        a=np.array([m3(m,i,k) for i in sel]); e[tag]={"mean":float(a.mean()),"ci":[float(x) for x in boot(a)]}
    out["models"][m]=e
def refrow(name,key_sn='F_al_sn',key_al='F_al'):
    g=lambda sel,k: float(np.mean([ref[i]['F'][name][k] for i in sel]))
    return {"dev_sn":g(dev,key_sn),"devD_sn":g(D,key_sn),"devD_al":g(D,key_al),"devU_sn":g(U,key_sn),"case_sn":g(cs,key_sn),"case_al":g(cs,key_al)}
out["cadcoder_released"]={**refrow('released'),"valid":sum(ref[i]['strict'] for i in ids)}
out["cadcoder_shell_typed"]={**refrow('shell_typed'),"valid":sum(ref[i]['valid']['shell_typed'] for i in ids)}
out["constant_box"]=refrow('constant_box'); out["gt_bbox"]=refrow('gt_bbox')
for i in ids:
    out["per_sheet"][i]={"dims":bool(hd[i]['has_dims']),"gt_bbox_sn":ref[i]['F']['gt_bbox']['F_al_sn'],"gt_bbox_al":ref[i]['F']['gt_bbox']['F_al'],"cadcoder_sn":ref[i]['F']['released']['F_al_sn'] if ref[i]['strict'] else None,
        **{m:{"valid":sum(r['per_sheet'][m][i]['strict'] for r in runs),"F_sn":m3(m,i,'F_sn'),"F_al":m3(m,i,'F_al')} for m in M}}
# size analysis on dimensioned sheets: longest-extent ratio prediction / ground truth
size={}
for i in D+cs:
    g=sorted(float(x) for x in metrics.bbox_dims(metrics.load_shape(f'work/gt/{i}.step')))
    size[i]={"gt_extents":[round(x,1) for x in g]}
    for m in M:
        rr=[]
        for rep,r in zip(REPS,runs):
            if not r['per_sheet'][m][i]['strict']: continue
            wd=f"work/{rep}_{m}_adapted" if os.path.isdir(f"work/{rep}_{m}_adapted") else f"work/{m}_adapted"
            e=sorted(float(x) for x in metrics.bbox_dims(metrics.load_shape(f'{wd}/{i}.step'))); rr.append([round(x,1) for x in e])
        size[i][m]=rr
out["size"]=size
json.dump(out,open('tables_v2.json','w'),indent=1)
f=lambda x:f"{x:.3f}"
for m in M:
    e=out["models"][m]; print(m,e["valid"],{k:f(e[k]["mean"]) for k in e if k!="valid"})
for n in ("cadcoder_released","cadcoder_shell_typed","constant_box","gt_bbox"):
    print(n,{k:(f(v) if isinstance(v,float) else v) for k,v in out[n].items()})
print("\nDimensioned dev sheets: GT extents vs predicted extents (sorted), and F_sn / F_al (3-run mean)")
for i in D:
    print(i,size[i]["gt_extents"])
    for m in M: print("   ",m.replace('claude-',''),size[i][m], "F_sn",f(out['per_sheet'][i][m]['F_sn']),"F_al",f(out['per_sheet'][i][m]['F_al']))
# check weighted average identity
for m in M:
    e=out["models"][m]; print(m,'check (6*devD_sn+13*devU_sn)/19 =',f((6*e['devD_sn']['mean']+13*e['devU_sn']['mean'])/19),'vs dev_sn',f(e['dev_sn']['mean']))
