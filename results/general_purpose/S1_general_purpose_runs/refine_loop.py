"""Render-and-compare refinement loop (no ground truth, no human in the loop).

Iteration 0 is the recorded single-pass generation (api/<model>.jsonl). For k = 1..K the model receives the sheet image,
a hidden-line rendering of the solid its current program produces (front, top, right side, isometric) or the execution
error, and its current program, and returns a program. The selected output is the last iteration whose program yields a
valid positive-volume STEP solid. Every iteration is recorded. The API key is read from the environment and never written.
Usage: python refine_loop.py --model claude-opus-5-5 --k 3
"""
import argparse, base64, datetime as dt, json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import anthropic
R = Path('/home/claude/unes21/pen2step'); P = Path('/home/claude/pilot')
sys.path.insert(0, str(R)); sys.path.insert(0, str(R / 'tools')); sys.path.insert(0, str(P))
import score_official as so
from score_api import adapt
import subprocess
ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); ap.add_argument('--k', type=int, default=3)
ap.add_argument('--effort', default='low'); ap.add_argument('--max-tokens', type=int, default=16000); ap.add_argument('--workers', type=int, default=3)
a = ap.parse_args()
OK_T = ("The first image is a hand-drawn sheet of one part. The second image shows the solid that the CadQuery program below produces, "
        "drawn from the front, the top, the right side and an isometric direction (grey lines are hidden edges; the bounding box is printed at the top). "
        "Compare the rendered solid with the sheet. If the solid does not match the part on the sheet, return a corrected CadQuery program; "
        "if it matches, return the program unchanged. Just the code, no other words.\n\nCurrent program:\n")
ERR_T = ("The image is a hand-drawn sheet of one part. The CadQuery program below was written for it but did not produce a valid solid. "
         "Error message:\n{err}\n\nReturn a corrected CadQuery program for the part on the sheet. Just the code, no other words.\n\nCurrent program:\n")
items = {}
for sp in ('benchmark/real', 'benchmark/case_study'):
    for l in (R / sp / 'manifest.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            m = json.loads(l); items[m['id']] = R / sp / m['image_mv']
first = {json.loads(l)['question_id']: json.loads(l) for l in (P / 'api' / f'{a.model}.jsonl').read_text().splitlines() if l.strip()}
outdir = P / 'loop'; outdir.mkdir(exist_ok=True); W = P / 'work' / f'loop_{a.model}'; W.mkdir(parents=True, exist_ok=True)
trace_path = outdir / f'{a.model}_trace.jsonl'; final_path = outdir / f'{a.model}.jsonl'
done = {json.loads(l)['question_id'] for l in final_path.read_text().splitlines() if l.strip()} if final_path.exists() else set()
client = anthropic.Anthropic(max_retries=4)
def b64(path): return base64.standard_b64encode(Path(path).read_bytes()).decode()
def img(path):
    return {"type": "image", "source": {"type": "base64", "media_type": 'image/png' if str(path).lower().endswith('.png') else 'image/jpeg', "data": b64(path)}}
def execute(pid, k, text):
    w = W / f'it{k}'; w.mkdir(exist_ok=True)
    r = so.run_official((pid, adapt(text), str(w), 120))
    png = None
    if r['strict']:
        png = w / f'{pid}.png'
        p = subprocess.run([sys.executable, str(P / 'render_views.py'), r['step'], str(png)], capture_output=True, text=True, timeout=180)
        if p.returncode != 0 or not png.exists(): png = None
    err = (r.get('runs_error') or r.get('official_error') or ('exported shape is not a valid positive-volume solid' if not r['strict'] else '')) or ''
    return r['strict'], png, err.strip().splitlines()[-1][:400] if err.strip() else ''
def one(pid):
    text = first[pid]['text']; trace = []; usage = {"input_tokens": 0, "output_tokens": 0}
    valid, png, err = execute(pid, 0, text)
    trace.append({"question_id": pid, "iteration": 0, "valid": valid, "error": err or None, "text": text})
    best = (0, text) if valid else None
    for k in range(1, a.k + 1):
        code = re.sub(r"```[a-zA-Z]*\n|```", "", text).strip()
        if valid and png is not None:
            content = [img(items[pid]), img(png), {"type": "text", "text": OK_T + code}]; mode = 'render'
        else:
            content = [img(items[pid]), {"type": "text", "text": ERR_T.format(err=err or 'unknown error') + code}]; mode = 'error'
        t0 = time.time()
        msg = client.messages.create(model=a.model, max_tokens=a.max_tokens, output_config={"effort": a.effort}, messages=[{"role": "user", "content": content}])
        new = "" if msg.stop_reason == "refusal" else "".join(b.text for b in msg.content if b.type == "text")
        usage["input_tokens"] += msg.usage.input_tokens; usage["output_tokens"] += msg.usage.output_tokens
        changed = re.sub(r"```[a-zA-Z]*\n|```", "", new).strip() != code
        text = new if new.strip() else text
        valid, png, err = execute(pid, k, text)
        trace.append({"question_id": pid, "iteration": k, "feedback": mode, "changed": changed, "valid": valid, "error": err or None, "model": msg.model,
                      "stop_reason": msg.stop_reason, "usage": {"input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens},
                      "request_id": getattr(msg, "_request_id", None), "gen_s": round(time.time() - t0, 1),
                      "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "text": text})
        if valid: best = (k, text)
    sel_k, sel = best if best else (a.k, text)
    final = {"question_id": pid, "requested_model": a.model, "model": a.model, "k": a.k, "effort": a.effort, "selected_iteration": sel_k,
             "n_changed": sum(t.get('changed', False) for t in trace), "usage": usage, "text": sel}
    return trace, final
todo = [p for p in items if p not in done]
print(a.model, 'loop: ', len(done), 'done,', len(todo), 'to run', flush=True)
with trace_path.open('a') as ft, final_path.open('a') as ff, ThreadPoolExecutor(a.workers) as ex:
    for trace, final in ex.map(one, todo):
        for t in trace: ft.write(json.dumps(t, ensure_ascii=False) + "\n")
        ff.write(json.dumps(final, ensure_ascii=False) + "\n"); ft.flush(); ff.flush()
        print(final['question_id'], 'selected it', final['selected_iteration'], 'changed', final['n_changed'], 'valid by it', [t['valid'] for t in trace], flush=True)
