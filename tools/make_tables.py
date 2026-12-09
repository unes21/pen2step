"""Print Tables 2-6 and A1-A3 of the benchmark paper from the score files in the repository.

No model is called and nothing is re-scored: the script only reads
  results/official_cadcoder/score/scores.json                       CAD-Coder validity, tokens, test subset
  results/general_purpose/S2_ground_truth_correction/scores/cc_merged_scores.json
                                                                    CAD-Coder fidelity under the corrected ground truth
  results/general_purpose/S2_ground_truth_correction/scores/final_v3.json
                                                                    general-purpose models, loop, per-sheet values
  results/general_purpose/S1_general_purpose_runs/all_models.json  general-purpose models under the v2.0.1 ground truth (Table A3)
  results/general_purpose/S1_general_purpose_runs/tables_v2.json   CAD-Coder and baselines under the v2.0.1 ground truth (Table A3)
  results/replay/stats.json, results/replay_case/stats.json         earlier configuration (Table 4)
  results/official_cadcoder/score/earlier_vs_official.json          shell fidelity, earlier vs official (Table 4)

Usage: python tools/make_tables.py [--out results/tables.md]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results"
MODELS = [("claude-opus-5-5", "Claude Opus 5.5"), ("claude-fable-5-2", "Claude Fable 5.2"),
          ("claude-sonnet-5-5", "Claude Sonnet 5.5"), ("claude-haiku-5-5", "Claude Haiku 5.5"),
          ("gpt-6.2-astra", "GPT-6.2 Astra"), ("gpt-6.2-sol", "GPT-6.2 Sol"),
          ("gemini-4-argon", "Gemini 4 Argon"), ("gemini-3.8-flash", "Gemini 3.8 Flash")]
SHORT = ["Opus 5.5", "Fable 5.2", "Sonnet 5.5", "Haiku 5.5", "GPT-6.2 Astra", "GPT-6.2 Sol", "Gemini 4 Argon", "Gemini 3.8 Flash"]


def load(p):
    return json.loads((R / p).read_text(encoding="utf-8"))


f3 = lambda x: f"{x:.3f}"
f2 = lambda x: f"{x:.2f}"
ci = lambda c: f"[{c[0]:.3f}, {c[1]:.3f}]"


def table(title, header, rows, note=None):
    out = [f"### {title}", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    if note:
        out += ["", note]
    return "\n".join(out) + "\n"


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    off = load("official_cadcoder/score/scores.json")
    cc = load("general_purpose/S2_ground_truth_correction/scores/cc_merged_scores.json")
    fv = load("general_purpose/S2_ground_truth_correction/scores/final_v3.json")
    v2 = load("general_purpose/S1_general_purpose_runs/tables_v2.json")
    am = load("general_purpose/S1_general_purpose_runs/all_models.json")
    ev = load("official_cadcoder/score/earlier_vs_official.json")
    st_dev, st_case = load("replay/stats.json"), load("replay_case/stats.json")
    S = fv["sets"]
    dev, devD, devU, case = S["dev"], S["devD"], S["devU"], S["case"]
    ps = cc["per_sheet"]
    md = []

    # Table 2: validity of CAD-Coder (validity does not depend on the ground truth)
    sub = off["subset100"]
    rows = [["CAD-Coder test subset (rendered)", sub["n"], sub["runs"], sub["official"], sub["strict"], f"{sub['median_tokens']:.0f}", 0]]
    for name, key in (("Development sheets (hand-drawn)", "development"), ("Case-study sheets (hand-drawn)", "case_study"), ("All hand-drawn sheets", "all")):
        d = off["sets"][key]
        rows.append([name, d["n"], d["runs"], d["official"], d["strict"], f"{d['median_tokens']:,.0f}", d["cut_at_3450"]])
    md.append(table("Table 2: Validity of CAD-Coder under its released protocol",
                    ["Image set", "n", "Program runs", "Valid, official", "Valid, strict", "Median output tokens", "Cut at token limit"], rows))

    # Table 3: CAD-Coder fidelity (corrected ground truth)
    D, C = cc["sets"]["development"], cc["sets"]["case_study"]
    def cell(d, k):
        return f"{f3(d[k])} {ci(d[k + '_ci'])}"
    rows = [["Model as released", f"{D['strict']}/19", "–", cell(D, "released_F_al_sn"), f"{C['strict']}/8", "–", cell(C, "released_F_al_sn")]]
    for label, k in (("+ longest edge rescaled to 100 mm", "rescale100"), ("+ full shell", "shell"), ("+ full shell, typed largest dimension", "shell_typed")):
        rows.append([label, f"{D['valid'][k]}/19", cell(D, k + "_F_al"), cell(D, k + "_F_al_sn"), f"{C['valid'][k]}/8", cell(C, k + "_F_al"), cell(C, k + "_F_al_sn")])
    for label, k in (("Constant 100 × 50 × 30 mm box", "constant_box"), ("Ground-truth-extent box", "gt_bbox")):
        rows.append([label, "19/19", f3(D[k + "_F_al"]), f3(D[k + "_F_al_sn"]), "8/8", f3(C[k + "_F_al"]), f3(C[k + "_F_al_sn"])])
    md.append(table("Table 3: Validity (strict) and F-score at 2% of the ground-truth diagonal",
                    ["Condition", "Dev. valid", "Dev. F aligned (mm)", "Dev. F scale-norm.", "Case valid", "Case F aligned (mm)", "Case F scale-norm."], rows))

    # Table 4: earlier configuration against the released protocol
    od, oc = off["sets"]["development"], off["sets"]["case_study"]
    e = lambda st, c: round(st["orig"]["conditions"][c]["SVR_mean"] * (19 if st is st_dev else 8))
    rows = [["Outputs ending at the token limit", "27/27", f"{off['sets']['all']['cut_at_3450']}/27"],
            ["Valid solids without shell: development", f"{e(st_dev, 'raw_mv_bare')}/19", f"{od['strict']}/19"],
            ["Valid solids without shell: case study", f"{e(st_case, 'raw_mv_bare')}/8", f"{oc['strict']}/8"],
            ["Valid solids with full shell", f"{e(st_dev, 'multiview_n1')}/19 and {e(st_case, 'multiview_n1')}/8",
             f"{od['valid']['shell']}/19 and {oc['valid']['shell']}/8"],
            ["F aligned with full shell: development (v2.0.1 ground truth)", f3(ev["old"]), f3(ev["new"])]]
    md.append(table("Table 4: The earlier configuration against the released protocol (measured rows)",
                    ["", "Earlier configuration", "Released protocol"], rows,
                    "The 27/27 row is the 2048-token control (results/token_control/summary.json)."))

    # Table 5: general-purpose models
    rows = []
    for m, label in MODELS:
        x = fv["models"][m]
        rows.append([label, f"{x['valid']}/81", f"{f3(x['dev_sn']['mean'])} {ci(x['dev_sn']['ci'])}", f3(x["devD_sn"]["mean"]), f3(x["devD_al"]["mean"]),
                     f3(x["devU_sn"]["mean"]), f3(x["case_sn"]["mean"]), f"{f3(x['case_al']['mean'])} {ci(x['case_al']['ci'])}"])
    F = lambda sel, cond, k: mean(ps[i]["F"][cond][k] for i in sel)
    rows.append(["CAD-Coder, as released", f"{cc['sets']['all']['strict']}/27", f"{f3(D['released_F_al_sn'])} {ci(D['released_F_al_sn_ci'])}",
                 f3(F(devD, "released", "F_al_sn")), "–", f3(F(devU, "released", "F_al_sn")), f3(C["released_F_al_sn"]), "–"])
    rows.append(["CAD-Coder + full shell, typed largest dimension", f"{cc['sets']['all']['valid']['shell_typed']}/27", f3(D["shell_typed_F_al_sn"]),
                 f3(F(devD, "shell_typed", "F_al_sn")), f3(F(devD, "shell_typed", "F_al")), f3(F(devU, "shell_typed", "F_al_sn")),
                 f3(C["shell_typed_F_al_sn"]), f"{f3(C['shell_typed_F_al'])} {ci(C['shell_typed_F_al_ci'])}"])
    for label, k in (("Constant 100 × 50 × 30 mm box", "constant_box"), ("Ground-truth-extent box", "gt_bbox")):
        rows.append([label, "–", f3(F(dev, k, "F_al_sn")), f3(F(devD, k, "F_al_sn")), f3(F(devD, k, "F_al")), f3(F(devU, k, "F_al_sn")),
                     f3(F(case, k, "F_al_sn")), f3(F(case, k, "F_al"))])
    md.append(table("Table 5: General-purpose models under the CAD-Coder instruction (mean of three runs)",
                    ["Model", "Valid", "Dev. all, F s-n (n = 19)", "Dev. dim., F s-n (n = 6)", "Dev. dim., F al. (n = 6)",
                     "Dev. undim., F s-n (n = 13)", "Case, F s-n (n = 8)", "Case, F al., mm (n = 8)"], rows))

    # Table 6: render-and-compare loop
    rows = []
    for m, label in MODELS[:2]:
        L = fv["loop"][m]
        rows.append([label, f"{L['dev_sn']['single']:.3f} → {L['dev_sn']['loop']:.3f}",
                     f"{L['dev_sn']['improved']} / {L['dev_sn']['worse']} (p = {L['dev_sn']['p']:.2f})",
                     f"{L['case_al']['single']:.3f} → {L['case_al']['loop']:.3f}"])
    md.append(table("Table 6: Render-and-compare loop (three rounds) against the single pass of the same run",
                    ["Model", "Dev. F scale-norm., single → loop", "Dev. sheets better / worse", "Case F aligned, single → loop"], rows,
                    "Validity and the number of changed sheets come from the loop traces (results/general_purpose/S1_general_purpose_runs/loop_trace)."))

    # Table A1: CAD-Coder per sheet
    yn = lambda b: "yes" if b else "no"
    rows = []
    for i in dev + case:
        p = ps[i]
        tok = f"{p['tokens']}*" if p["reached_limit"] else str(p["tokens"])
        rows.append([i, tok, p["solids"], yn(p["runs"]), yn(p["official"]), yn(p["strict"]),
                     f2(p["F"]["released"]["F_al_sn"]) if p["strict"] else "–", yn(p["valid"]["shell"])])
    md.append(table("Table A1: CAD-Coder under its released protocol on every hand-drawn sheet",
                    ["Sheet", "Output tokens", "Solids", "Program runs", "Valid, official", "Valid, strict", "F scale-norm.", "Valid with shell"], rows,
                    "* Within 10 tokens of the 3450-token limit."))

    # Table A2: general-purpose models per sheet
    rows = []
    for i in dev + case:
        q = fv["per_sheet"][i]
        vals = [f2(q[m]["F_sn"]) + ("*" if q[m]["valid"] < 3 else "") for m, _ in MODELS]
        rows.append([i, "D" if q["dims"] else "U", *vals, "–" if q["cc_sn"] is None else f2(q["cc_sn"]), f2(q["gtbox_sn"])])
    md.append(table("Table A2: Scale-normalised F-score of the general-purpose models on every sheet (mean of three runs)",
                    ["Sheet", "D/U", *SHORT, "CAD-Coder", "GT-extent box"], rows, "* One invalid output among the three runs."))

    # Table A3: v2.0.1 ground truth against the corrected ground truth
    rows = []
    for m, label in MODELS:
        o, n = am["models"][m], fv["models"][m]
        rows.append([label] + [f"{o[k]['mean']:.3f} → {n[k]['mean']:.3f}" for k in ("dev_sn", "devD_sn", "devD_al", "devU_sn")] + [f3(n["case_al"]["mean"])])
    o = v2["cadcoder_released"]
    rows.append(["CAD-Coder, as released", f"{o['dev_sn']:.3f} → {D['released_F_al_sn']:.3f}", f"{o['devD_sn']:.3f} → {F(devD, 'released', 'F_al_sn'):.3f}", "–",
                 f"{o['devU_sn']:.3f} → {F(devU, 'released', 'F_al_sn'):.3f}", "–"])
    for label, k, kk in (("Constant box", "constant_box", "constant_box"), ("Ground-truth-extent box", "gt_bbox", "gt_bbox")):
        o = v2[k]
        rows.append([label, f"{o['dev_sn']:.3f} → {F(dev, kk, 'F_al_sn'):.3f}", f"{o['devD_sn']:.3f} → {F(devD, kk, 'F_al_sn'):.3f}",
                     f"{o['devD_al']:.3f} → {F(devD, kk, 'F_al'):.3f}", f"{o['devU_sn']:.3f} → {F(devU, kk, 'F_al_sn'):.3f}", f3(F(case, kk, "F_al"))])
    md.append(table("Table A3: Main results under the ground truth of release v2.0.1 and under the corrected ground truth",
                    ["Model", "Dev. all, F s-n", "Dev. dim., F s-n", "Dev. dim., F al.", "Dev. undim., F s-n", "Case, F al."], rows))

    text = "\n".join(md)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
