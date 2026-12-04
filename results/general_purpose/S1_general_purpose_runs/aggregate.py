"""Aggregate three independent API runs per model (per-sheet mean over runs, bootstrap over sheets) and the render-and-compare loop."""
import json,sys,csv
import numpy as np
from scipy.stats import wilcoxon
sys.path.insert(0,'/home/claude/unes21/pen2step')
from src.stats import boot, wilson
runs=[json.load(open(f)) for f in ('api_scores.json','api_rep2_scores.json','api_rep3_scores.json')]
loop=json.load(open('loop_scores.json'))
base=runs[0]['baselines']; ids=sorted(base); dev=[i for i in ids if i.startswith('real')]; cs=[i for i in ids if i.startswith('cs')]
dims=runs[0]['per_sheet']['claude-opus-5-5']; devD=[i for i in dev if dims[i]['has_dims']]; devU=[i for i in dev if not dims[i]['has_dims']]
def wil(a,y):
    nz=int((a!=y).sum()); return (float(wilcoxon(a,y,zero_method='wilcox',method='exact' if nz<=25 else 'auto').pvalue) if nz else 1.0), nz
rows=[];out={}
for m in ('claude-opus-5-5','claude-fable-5-2','claude-sonnet-5-5','claude-haiku-5-5'):
    ps=[r['per_sheet'][m] for r in runs]
    valid=[sum(p[i]['strict'] for i in ids) for p in ps]
    mean=lambda sel,k: np.array([np.mean([p[i][k] for p in ps]) for i in sel])
    perrun=lambda sel,k: [float(np.mean([p[i][k] for i in sel])) for p in ps]
    d={"valid_per_run":valid,"valid_pooled":sum(valid),"wilson_pooled":list(wilson(sum(valid),81)),
       "median_tokens":float(np.median([p[i]['output_tokens'] for p in ps for i in ids]))}
    for tag,sel,k,bk in (("dev19_sn",dev,'F_sn',('cc_sn','const_sn','gtbox_sn')),("devD6_al",devD,'F_al',('cc_typed_al','const_al','gtbox_al')),
                         ("devU13_sn",devU,'F_sn',('cc_sn','const_sn','gtbox_sn')),("case8_al",cs,'F_al',('cc_typed_al','const_al','gtbox_al')),("all27_sn",ids,'F_sn',('cc_sn','const_sn','gtbox_sn'))):
        a=mean(sel,k); e={"mean":float(a.mean()),"ci":[float(x) for x in boot(a)],"per_run":perrun(sel,k)}
        for b in bk:
            y=np.array([base[i][b] for i in sel]); p,nz=wil(a,y); e[b]={"baseline":float(y.mean()),"above":int((a>y).sum()),"n":len(sel),"p":p}
        d[tag]=e
    out[m]=d
    print(f"\n### {m}: valid per run {valid} (pooled {sum(valid)}/81), median tokens {d['median_tokens']:.0f}")
    for tag in ("dev19_sn","devD6_al","devU13_sn","case8_al","all27_sn"):
        e=d[tag]; print(f"  {tag}: {e['mean']:.3f} [{e['ci'][0]:.3f},{e['ci'][1]:.3f}] runs {[round(x,3) for x in e['per_run']]} | "+" | ".join(f"{b} {e[b]['baseline']:.3f} above {e[b]['above']}/{e[b]['n']} p={e[b]['p']:.2g}" for b in e if isinstance(e[b],dict)))
print("\n### render-and-compare loop (K=3) vs the same model's run 1")
lo={}
for m in ('claude-opus-5-5','claude-fable-5-2'):
    L=loop['per_sheet'][m]; S=runs[0]['per_sheet'][m]; tr=[json.loads(l) for l in open(f'loop/{m}.jsonl')]
    d={"valid_single":sum(S[i]['strict'] for i in ids),"valid_loop":sum(L[i]['strict'] for i in ids),"sheets_changed":sum(t['n_changed']>0 for t in tr),
       "calls":3*27,"input_tokens":sum(t['usage']['input_tokens'] for t in tr),"output_tokens":sum(t['usage']['output_tokens'] for t in tr)}
    for tag,sel,k in (("dev19_sn",dev,'F_sn'),("case8_al",cs,'F_al'),("all27_sn",ids,'F_sn')):
        a=np.array([L[i][k] for i in sel]); b=np.array([S[i][k] for i in sel]); p,nz=wil(a,b)
        d[tag]={"single":float(b.mean()),"loop":float(a.mean()),"loop_ci":[float(x) for x in boot(a)],"improved":int((a>b+1e-9).sum()),"worse":int((a<b-1e-9).sum()),"p":p,"n_nonzero":nz}
    lo[m]=d; print(m,json.dumps(d))
json.dump({"three_runs":out,"loop":lo},open('aggregate.json','w'),indent=1)
with open('/mnt/user-data/outputs/Pen2STEP_API_Claude_summary.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['condition','valid (3 runs, of 81)','median output tokens','dev19 F scale-norm [95% CI]','dev dimensioned 6 F aligned mm','dev undimensioned 13 F scale-norm','case 8 F aligned mm [95% CI]','all 27 F scale-norm'])
    f3=lambda e: f"{e['mean']:.3f} [{e['ci'][0]:.3f}, {e['ci'][1]:.3f}]"
    for m,d in out.items():
        w.writerow([m+' (mean of 3 runs)',f"{d['valid_pooled']}/81",d['median_tokens'],f3(d['dev19_sn']),f"{d['devD6_al']['mean']:.3f}",f"{d['devU13_sn']['mean']:.3f}",f3(d['case8_al']),f"{d['all27_sn']['mean']:.3f}"])
    for m,d in lo.items():
        w.writerow([m+' + render-and-compare loop K=3 (from run 1)',f"{d['valid_loop']}/27",'',f"{d['dev19_sn']['loop']:.3f} (single pass run 1: {d['dev19_sn']['single']:.3f})",'','',f"{d['case8_al']['loop']:.3f} (single: {d['case8_al']['single']:.3f})",f"{d['all27_sn']['loop']:.3f} (single: {d['all27_sn']['single']:.3f})"])
    w.writerow(['CAD-Coder released (Draft 3)','21/27 strict','2880','0.078','0.085 (shell + typed dimension)','0.073','0.166 (shell + typed dimension)','0.102'])
    w.writerow(['Constant 100x50x30 box','','','0.185','0.126','0.199','0.080','0.173'])
    w.writerow(['Ground-truth-extent box','','','0.407','0.326','0.445','0.576','0.457'])
