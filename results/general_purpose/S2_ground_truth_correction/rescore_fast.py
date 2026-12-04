"""Re-score only the sheets whose ground truth changed, reusing the solids already built from the recorded generations."""
import json,sys,glob,os,copy,time
from pathlib import Path
R=Path('/home/claude/unes21/pen2step'); sys.path.insert(0,str(R)); sys.path.insert(0,str(R/'tools'))
import cadquery as cq, numpy as np
from concurrent.futures import ProcessPoolExecutor
from src.replay import score_pair
P=Path('/home/claude/pilot'); W=P/'work'; G=W/'gt_v3'; G.mkdir(exist_ok=True)
CH=['real_14']
def main():
    code={json.loads(l)['id']:json.loads(l)['code'] for l in open(R/'benchmark/real/manifest.jsonl')}
    for i in CH:
        ns={}; exec(code[i],ns); cq.exporters.export(ns['result'],str(G/f'{i}.step'))
    jobs=[];idx=[]
    for src in sys.argv[1:]:
        S=json.load(open(P/f'{src}_scores.json'))
        for name in S['per_sheet']:
            cands=[W/f'{src}_{name}_adapted', W/f'{name}_adapted'] if src=='api' else [W/f'{src}_{name}_adapted']
            d=[c for c in cands if c.exists()]; assert d,(src,name); d=d[0]
            for i in CH:
                e=S['per_sheet'][name][i]; st=d/f'{i}.step'
                if e['strict']: assert st.exists(),st
                jobs.append((str(st) if e['strict'] else None, str(G/f'{i}.step'))); idx.append((src,name,i))
    t=time.time()
    with ProcessPoolExecutor(2) as ex: sc=list(ex.map(score_pair,jobs,chunksize=2))
    out={}
    for (src,name,i),s in zip(idx,sc):
        g=lambda k: float(s.get(k) or 0) if s.get('valid') else 0.0
        out.setdefault(src,{}).setdefault(name,{})[i]={"F_al":g('F_al'),"F_sn":g('F_al_sn')}
    json.dump(out,open(P/'v3/rescored_part.json','a' if False else 'w'),indent=1) if len(sys.argv)>20 else None
    for src in out: json.dump(out[src],open(P/f'v3/{src}_changed.json','w'),indent=1)
    print(len(jobs),'pairs',round(time.time()-t),'s')
if __name__=='__main__': main()
