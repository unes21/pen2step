"""Score recorded API generations with the repository's scorer (tools/score_official.py functions).
Two export conventions are reported:
  verbatim : CAD-Coder script as released (program must run as plain Python and define `solid`)
  adapted  : a no-op show_object() is defined and the CadQuery convention variable `result` is exported
"""
import json,sys,glob
from pathlib import Path
R=Path('/home/claude/unes21/pen2step'); sys.path.insert(0,str(R)); sys.path.insert(0,str(R/'tools'))
import cadquery as cq, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import wilcoxon
from src.replay import score_pair
from src.stats import boot, wilson
import score_official as so
P=Path('/home/claude/pilot'); W=P/'work'; (W/'gt').mkdir(parents=True,exist_ok=True)
SRC=sys.argv[1] if len(sys.argv)>1 else 'api'
STUB="def show_object(*a, **k):\n    pass\n"
def adapt(t):
    import re
    t=re.sub(r"```[a-zA-Z]*\n|```","",t)
    return STUB+t+"\ntry:\n    solid = result\nexcept NameError:\n    pass\n"
def main():
    gt={};dims={}
    for sp in ('benchmark/real','benchmark/case_study'):
        for l in open(R/sp/'manifest.jsonl'):
            m=json.loads(l); p=W/'gt'/f"{m['id']}.step"
            if not p.exists():
                ns={}; exec(m['code'],ns); cq.exporters.export(ns['result'],str(p))
            gt[m['id']]=str(p); dims[m['id']]=bool(m.get('has_dims'))
    ref=json.load(open(R/'results/official_cadcoder/score/scores.json'))['per_sheet']
    ids=sorted(gt); dev=[i for i in ids if i.startswith('real')]; cs=[i for i in ids if i.startswith('cs')]
    devD=[i for i in dev if dims[i]]; devU=[i for i in dev if not dims[i]]
    allres={}
    with ProcessPoolExecutor(2) as ex:
        for f in sorted(glob.glob(str(P/SRC/'*.jsonl'))):
            name=Path(f).stem; gen={json.loads(l)["question_id"]:json.loads(l) for l in open(f)}
            assert set(gen)==set(ids)
            wv=W/(SRC+'_'+name+'_verbatim'); wa=W/(SRC+'_'+name+'_adapted'); wv.mkdir(exist_ok=True); wa.mkdir(exist_ok=True)
            ver=list(ex.map(so.run_official,[(i,gen[i]['text'],str(wv),120) for i in ids]))
            ada=list(ex.map(so.run_official,[(i,adapt(gen[i]['text']),str(wa),120) for i in ids]))
            sc=list(ex.map(score_pair,[(r['step'] if r['strict'] else None, gt[i]) for r,i in zip(ada,ids)]))
            out={}
            for i,v,r,s in zip(ids,ver,ada,sc):
                g=lambda k: float(s.get(k) or 0) if s.get('valid') else 0.0
                out[i]={"has_dims":dims[i],"verbatim_official":v['official'],"runs":r['runs'],"strict":r['strict'],
                        "error":(r.get('runs_error') or r.get('official_error') or '')[-200:] or None,
                        "output_tokens":gen[i]['usage']['output_tokens'],"F_al":g('F_al'),"F_sn":g('F_al_sn')}
            allres[name]=out
    base={i:{"cc_sn":ref[i]['F']['released']['F_al_sn'],"cc_typed_al":ref[i]['F']['shell_typed']['F_al'],
             "const_sn":ref[i]['F']['constant_box']['F_al_sn'],"const_al":ref[i]['F']['constant_box']['F_al'],
             "gtbox_sn":ref[i]['F']['gt_bbox']['F_al_sn'],"gtbox_al":ref[i]['F']['gt_bbox']['F_al'],"ceiling":ref[i]['ceiling']} for i in ids}
    def cmp(a,sel,k):
        y=np.array([base[i][k] for i in sel]); nz=int((a!=y).sum())
        p=float(wilcoxon(a,y,zero_method='wilcox',method='exact').pvalue) if nz else 1.0
        return {"baseline_mean":float(y.mean()),"model_above":int((a>y).sum()),"p":p,"n_nonzero":nz}
    summ={}
    for name,out in allres.items():
        S={"verbatim_official_valid":sum(out[i]['verbatim_official'] for i in ids),
           "median_output_tokens":float(np.median([out[i]['output_tokens'] for i in ids]))}
        for tag,sel,mk,ks in (("dev19_sn",dev,'F_sn',('cc_sn','const_sn','gtbox_sn')),("devD6_al",devD,'F_al',('cc_typed_al','const_al','gtbox_al')),
                              ("devU13_sn",devU,'F_sn',('cc_sn','const_sn','gtbox_sn')),("case8_al",cs,'F_al',('cc_typed_al','const_al','gtbox_al')),
                              ("all27_sn",ids,'F_sn',('cc_sn','const_sn','gtbox_sn'))):
            a=np.array([out[i][mk] for i in sel]); k=sum(out[i]['strict'] for i in sel)
            S[tag]={"n":len(sel),"valid":k,"wilson":list(wilson(k,len(sel))),"mean":float(a.mean()),"ci":list(boot(a)),**{c:cmp(a,sel,c) for c in ks}}
        summ[name]=S
    json.dump({"per_sheet":allres,"baselines":base,"summary":summ},open(P/(SRC+'_scores.json'),'w'),indent=1)
    for name,S in summ.items():
        print(f"\n### {name}: verbatim official {S['verbatim_official_valid']}/27, median tokens {S['median_output_tokens']:.0f}")
        for tag in ("dev19_sn","devD6_al","devU13_sn","case8_al","all27_sn"):
            d=S[tag]; print(f"  {tag}: valid {d['valid']}/{d['n']}  F={d['mean']:.3f} [{d['ci'][0]:.3f},{d['ci'][1]:.3f}] | "+" | ".join(f"{k} {d[k]['baseline_mean']:.3f} above {d[k]['model_above']}/{d['n']} p={d[k]['p']:.2g}" for k in d if isinstance(d[k],dict)))
        bad=[(i,allres[name][i]['error']) for i in ids if not allres[name][i]['strict']]
        for i,e in bad: print('   INVALID',i,(e or '').strip().splitlines()[-1][:160] if e else '')
if __name__=='__main__': main()
