"""Record one generation per sheet from an Anthropic model under the CAD-Coder released instruction.

Protocol (mirrors Section 4.1 of the benchmark paper as far as a hosted API allows):
  instruction : "Generate the CADQuery code needed to create the CAD for the provided image. Just the code, no other words."
  input       : the same single sheet image sent to CAD-Coder (benchmark/*/images), unmodified bytes
  output      : one generation per sheet, no system prompt, no tools, no execution feedback, no retry on content
  decoding    : provider defaults (sampling parameters are not settable on these models); effort recorded
The API key is read from the environment and never written.
Usage: python record_official_api.py --model claude-opus-5-5 --out api/claude-opus-5-5.jsonl
"""
import argparse, base64, datetime as dt, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import anthropic
R = Path('/home/claude/unes21/pen2step')
INSTR = "Generate the CADQuery code needed to create the CAD for the provided image. Just the code, no other words."
ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--effort', default='low'); ap.add_argument('--max-tokens', type=int, default=16000); ap.add_argument('--workers', type=int, default=4)
a = ap.parse_args()
items = []
for sp in ('benchmark/real', 'benchmark/case_study'):
    for l in (R / sp / 'manifest.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            m = json.loads(l); items.append((m['id'], R / sp / m['image_mv']))
out = Path(a.out); done = set()
if out.exists():
    done = {json.loads(l)['question_id'] for l in out.read_text().splitlines() if l.strip()}
client = anthropic.Anthropic(max_retries=4)
def call(it):
    pid, path = it
    mt = 'image/png' if path.suffix.lower() == '.png' else 'image/jpeg'
    kw = dict(model=a.model, max_tokens=a.max_tokens, messages=[{"role": "user", "content": [
        {"type": "image", "source": {"type": "base64", "media_type": mt, "data": base64.standard_b64encode(path.read_bytes()).decode()}},
        {"type": "text", "text": INSTR}]}])
    eff = a.effort
    t0 = time.time()
    try:
        msg = client.messages.create(output_config={"effort": eff}, **kw)
    except anthropic.BadRequestError as e:
        if 'effort' not in str(e) and 'output_config' not in str(e):
            raise
        eff = None; msg = client.messages.create(**kw)
    text = "" if msg.stop_reason == "refusal" else "".join(b.text for b in msg.content if b.type == "text")
    return {"question_id": pid, "image": str(path.relative_to(R)), "instruction": INSTR, "requested_model": a.model, "model": msg.model,
            "effort": eff, "max_tokens": a.max_tokens, "stop_reason": msg.stop_reason,
            "usage": {"input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens},
            "request_id": getattr(msg, "_request_id", None), "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "gen_s": round(time.time() - t0, 1), "sdk": anthropic.__version__, "text": text}
todo = [it for it in items if it[0] not in done]
print(a.model, len(done), 'recorded,', len(todo), 'to call', flush=True)
with out.open('a', encoding='utf-8') as fh, ThreadPoolExecutor(a.workers) as ex:
    for r in ex.map(call, todo):
        fh.write(json.dumps(r, ensure_ascii=False) + "\n"); fh.flush()
        print(r['question_id'], r['model'], r['stop_reason'], r['usage']['output_tokens'], 'tok', r['gen_s'], 's', 'effort', r['effort'], flush=True)
