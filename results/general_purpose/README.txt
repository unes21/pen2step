Pen2STEP-Bench: supplementary material

S1_general_purpose_runs/
  The 648 recorded generations of the eight general-purpose models (three runs x 27 sheets),
  the render-and-compare traces, the recording, rendering, scoring and aggregation scripts,
  and the notebook used for the OpenAI and Gemini models. Score files in this folder were
  computed with the ground truth of release v2.0.1.

S2_ground_truth_correction/
  manifest_real_v2.0.1.jsonl   development-sheet manifest of release v2.0.1
  manifest_corrected.jsonl     manifest with the corrected ground truth of real_09, real_13,
                               real_14, real_16 and real_17
  manifest.patch               difference between the two
  scores/                      scores of all models under the corrected ground truth
                               (final_v3.json and final_v3.txt hold the numbers of Tables 3, 5, 6, A2, A3)
  figures/                     Figures 1, 2, 5 and 6 as regenerated with the corrected ground truth
  rescore_fast.py, final_v3.py, make_figs_v3.py   scripts that produced them

No API keys are contained in any file.

S1_general_purpose_runs/Pen2STEP_GPT_Gemini_Colab.ipynb
  The Colab notebook with which the OpenAI and Google outputs (ext1, ext2, ext3) were recorded on
  1 December 2026, kept exactly as it was run; its instructions to the operator are in Turkish. It sends
  each of the 27 sheets with the official CAD-Coder instruction to gpt-6.2-astra, gpt-6.2-sol,
  gemini-4-argon and gemini-3.8-flash, three runs each, at provider defaults, and writes the raw answers
  to JSONL. It does not score. API keys are typed in at run time and are not stored in the notebook.
  Scoring of all recorded outputs: score_api.py (ground truth of v2.0.1) and, under the corrected
  ground truth, S2_ground_truth_correction/final_v3.py and the scores in S2_ground_truth_correction/scores;
  tools/make_tables.py prints the tables of the paper from those scores.
