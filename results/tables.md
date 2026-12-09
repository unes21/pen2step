### Table 2: Validity of CAD-Coder under its released protocol

| Image set | n | Program runs | Valid, official | Valid, strict | Median output tokens | Cut at token limit |
|---|---|---|---|---|---|---|
| CAD-Coder test subset (rendered) | 100 | 100 | 100 | 98 | 488 | 0 |
| Development sheets (hand-drawn) | 19 | 17 | 15 | 14 | 2,975 | 3 |
| Case-study sheets (hand-drawn) | 8 | 7 | 7 | 7 | 2,836 | 1 |
| All hand-drawn sheets | 27 | 24 | 22 | 21 | 2,880 | 4 |

### Table 3: Validity (strict) and F-score at 2% of the ground-truth diagonal

| Condition | Dev. valid | Dev. F aligned (mm) | Dev. F scale-norm. | Case valid | Case F aligned (mm) | Case F scale-norm. |
|---|---|---|---|---|---|---|
| Model as released | 14/19 | – | 0.079 [0.044, 0.117] | 7/8 | – | 0.160 [0.077, 0.256] |
| + longest edge rescaled to 100 mm | 14/19 | 0.067 [0.035, 0.102] | 0.079 [0.044, 0.117] | 7/8 | 0.032 [0.000, 0.077] | 0.156 [0.075, 0.249] |
| + full shell | 15/19 | 0.068 [0.036, 0.103] | 0.080 [0.046, 0.118] | 7/8 | 0.032 [0.000, 0.077] | 0.156 [0.075, 0.249] |
| + full shell, typed largest dimension | 15/19 | 0.073 [0.041, 0.108] | 0.080 [0.045, 0.118] | 7/8 | 0.166 [0.086, 0.257] | 0.154 [0.075, 0.245] |
| Constant 100 × 50 × 30 mm box | 19/19 | 0.174 | 0.161 | 8/8 | 0.080 | 0.143 |
| Ground-truth-extent box | 19/19 | 0.413 | 0.413 | 8/8 | 0.576 | 0.575 |

### Table 4: The earlier configuration against the released protocol (measured rows)

|  | Earlier configuration | Released protocol |
|---|---|---|
| Outputs ending at the token limit | 27/27 | 4/27 |
| Valid solids without shell: development | 0/19 | 14/19 |
| Valid solids without shell: case study | 0/8 | 7/8 |
| Valid solids with full shell | 19/19 and 8/8 | 15/19 and 7/8 |
| F aligned with full shell: development (v2.0.1 ground truth) | 0.092 | 0.071 |

The 27/27 row is the 2048-token control (results/token_control/summary.json).

### Table 5: General-purpose models under the CAD-Coder instruction (mean of three runs)

| Model | Valid | Dev. all, F s-n (n = 19) | Dev. dim., F s-n (n = 6) | Dev. dim., F al. (n = 6) | Dev. undim., F s-n (n = 13) | Case, F s-n (n = 8) | Case, F al., mm (n = 8) |
|---|---|---|---|---|---|---|---|
| Claude Opus 5.5 | 78/81 | 0.507 [0.372, 0.643] | 0.771 | 0.580 | 0.386 | 0.897 | 0.897 [0.783, 0.982] |
| Claude Fable 5.2 | 81/81 | 0.529 [0.375, 0.689] | 0.772 | 0.683 | 0.417 | 0.946 | 0.932 [0.837, 0.987] |
| Claude Sonnet 5.5 | 81/81 | 0.487 [0.357, 0.623] | 0.679 | 0.504 | 0.398 | 0.727 | 0.729 [0.480, 0.937] |
| Claude Haiku 5.5 | 80/81 | 0.530 [0.404, 0.660] | 0.790 | 0.463 | 0.410 | 0.656 | 0.615 [0.430, 0.800] |
| GPT-6.2 Astra | 81/81 | 0.541 [0.397, 0.685] | 0.765 | 0.772 | 0.438 | 0.946 | 0.947 [0.874, 0.991] |
| GPT-6.2 Sol | 81/81 | 0.527 [0.379, 0.678] | 0.765 | 0.772 | 0.418 | 0.930 | 0.930 [0.825, 0.991] |
| Gemini 4 Argon | 81/81 | 0.550 [0.417, 0.679] | 0.789 | 0.619 | 0.439 | 0.888 | 0.929 [0.864, 0.978] |
| Gemini 3.8 Flash | 80/81 | 0.604 [0.472, 0.731] | 0.801 | 0.776 | 0.512 | 0.926 | 0.926 [0.820, 0.988] |
| CAD-Coder, as released | 21/27 | 0.079 [0.044, 0.117] | 0.087 | – | 0.075 | 0.160 | – |
| CAD-Coder + full shell, typed largest dimension | 22/27 | 0.080 | 0.086 | 0.087 | 0.077 | 0.154 | 0.166 [0.086, 0.257] |
| Constant 100 × 50 × 30 mm box | – | 0.161 | 0.157 | 0.121 | 0.163 | 0.143 | 0.080 |
| Ground-truth-extent box | – | 0.413 | 0.333 | 0.334 | 0.450 | 0.575 | 0.576 |

### Table 6: Render-and-compare loop (three rounds) against the single pass of the same run

| Model | Dev. F scale-norm., single → loop | Dev. sheets better / worse | Case F aligned, single → loop |
|---|---|---|---|
| Claude Opus 5.5 | 0.488 → 0.518 | 3 / 4 (p = 0.58) | 0.979 → 0.979 |
| Claude Fable 5.2 | 0.525 → 0.536 | 5 / 1 (p = 0.31) | 0.932 → 0.932 |

Validity and the number of changed sheets come from the loop traces (results/general_purpose/S1_general_purpose_runs/loop_trace).

### Table A1: CAD-Coder under its released protocol on every hand-drawn sheet

| Sheet | Output tokens | Solids | Program runs | Valid, official | Valid, strict | F scale-norm. | Valid with shell |
|---|---|---|---|---|---|---|---|
| real_01 | 2512 | 6 | yes | yes | yes | 0.11 | yes |
| real_02 | 3050 | 10 | yes | yes | yes | 0.11 | yes |
| real_03 | 3015 | 5 | yes | yes | yes | 0.22 | yes |
| real_04 | 2934 | 7 | yes | yes | yes | 0.01 | yes |
| real_05 | 2334 | 2 | yes | no | no | – | no |
| real_06 | 3450* | 0 | yes | no | no | – | no |
| real_07 | 2756 | 8 | no | no | no | – | no |
| real_08 | 2278 | 6 | yes | yes | yes | 0.07 | yes |
| real_09 | 2378 | 9 | yes | yes | no | – | no |
| real_10 | 3446* | 13 | yes | yes | yes | 0.13 | yes |
| real_11 | 2779 | 9 | yes | yes | yes | 0.22 | yes |
| real_12 | 3450* | 12 | no | no | no | – | yes |
| real_13 | 2989 | 9 | yes | yes | yes | 0.10 | yes |
| real_14 | 3260 | 16 | yes | yes | yes | 0.04 | yes |
| real_15 | 3407 | 13 | yes | yes | yes | 0.26 | yes |
| real_16 | 2044 | 2 | yes | yes | yes | 0.16 | yes |
| real_17 | 2847 | 11 | yes | yes | yes | 0.02 | yes |
| real_18 | 2975 | 13 | yes | yes | yes | 0.02 | yes |
| real_19 | 3450* | 13 | yes | yes | yes | 0.04 | yes |
| cs_01 | 2880 | 11 | yes | yes | yes | 0.37 | yes |
| cs_02 | 2803 | 11 | yes | yes | yes | 0.06 | yes |
| cs_03 | 2756 | 7 | yes | yes | yes | 0.08 | yes |
| cs_05 | 2635 | 5 | yes | yes | yes | 0.37 | yes |
| cs_07 | 3420 | 13 | yes | yes | yes | 0.15 | yes |
| cs_13 | 2869 | 11 | yes | yes | yes | 0.14 | yes |
| cs_18 | 3450* | 2 | no | no | no | – | no |
| cs_19 | 2795 | 5 | yes | yes | yes | 0.11 | yes |

* Within 10 tokens of the 3450-token limit.

### Table A2: Scale-normalised F-score of the general-purpose models on every sheet (mean of three runs)

| Sheet | D/U | Opus 5.5 | Fable 5.2 | Sonnet 5.5 | Haiku 5.5 | GPT-6.2 Astra | GPT-6.2 Sol | Gemini 4 Argon | Gemini 3.8 Flash | CAD-Coder | GT-extent box |
|---|---|---|---|---|---|---|---|---|---|---|---|
| real_01 | D | 0.19 | 0.13 | 0.25 | 0.81 | 0.09 | 0.09 | 0.46 | 0.33 | 0.11 | 0.28 |
| real_02 | D | 0.95 | 0.95 | 0.27 | 0.38 | 0.95 | 0.95 | 0.93 | 0.95 | 0.11 | 0.16 |
| real_03 | D | 0.93 | 0.93 | 0.93 | 0.93 | 0.92 | 0.92 | 0.92 | 0.92 | 0.22 | 0.60 |
| real_04 | U | 0.13 | 0.14 | 0.12 | 0.12 | 0.13 | 0.13 | 0.14 | 0.17 | 0.01 | 0.33 |
| real_05 | U | 0.23* | 0.28 | 0.34 | 0.12 | 0.12 | 0.11 | 0.27 | 0.71 | – | 0.31 |
| real_06 | U | 0.15 | 0.22 | 0.47 | 0.38 | 0.55 | 0.51 | 0.15 | 0.51 | – | 0.80 |
| real_07 | U | 0.49 | 0.52 | 0.55 | 0.34 | 0.37 | 0.26 | 0.08 | 0.23 | – | 0.32 |
| real_08 | U | 0.13 | 0.14 | 0.20 | 0.12 | 0.20 | 0.16 | 0.70 | 0.69 | 0.07 | 0.96 |
| real_09 | U | 0.54 | 0.19 | 0.29 | 0.27 | 0.53 | 0.50 | 0.91 | 0.44 | – | 0.76 |
| real_10 | U | 0.16 | 0.17 | 0.79 | 0.62 | 0.27 | 0.23 | 0.15 | 0.23 | 0.13 | 0.55 |
| real_11 | U | 0.65 | 0.30 | 0.52 | 0.34 | 0.27 | 0.23 | 0.59 | 0.62 | 0.22 | 0.16 |
| real_12 | U | 0.47 | 0.45 | 0.17 | 0.48 | 0.55 | 0.64 | 0.53 | 0.38 | – | 0.16 |
| real_13 | U | 0.91 | 0.93 | 0.90 | 0.90 | 0.93 | 0.93 | 0.71 | 0.74 | 0.10 | 0.39 |
| real_14 | U | 0.19 | 0.20 | 0.24 | 0.36 | 0.21 | 0.20 | 0.19 | 0.14* | 0.04 | 0.41 |
| real_15 | U | 0.52 | 0.95 | 0.42 | 0.74 | 0.63 | 0.60 | 0.72 | 0.90 | 0.26 | 0.10 |
| real_16 | U | 0.45 | 0.94 | 0.15 | 0.55 | 0.93 | 0.93 | 0.57 | 0.91 | 0.16 | 0.59 |
| real_17 | D | 0.91 | 0.99 | 0.99 | 0.98 | 0.99 | 0.99 | 0.99 | 0.98 | 0.02 | 0.11 |
| real_18 | D | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.79 | 1.00 | 0.02 | 0.72 |
| real_19 | D | 0.64 | 0.64 | 0.64 | 0.64 | 0.64 | 0.64 | 0.64 | 0.63 | 0.04 | 0.13 |
| cs_01 | D | 0.65* | 0.97 | 0.16 | 0.20 | 0.71 | 0.58 | 0.97 | 0.57 | 0.37 | 0.29 |
| cs_02 | D | 0.96 | 0.96 | 0.96 | 0.61 | 0.96 | 0.96 | 0.35 | 0.96 | 0.06 | 0.30 |
| cs_03 | D | 0.94 | 0.94 | 0.19 | 0.69 | 0.94 | 0.94 | 0.94 | 0.94 | 0.08 | 0.28 |
| cs_05 | D | 1.00 | 1.00 | 0.87 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.37 | 1.00 |
| cs_07 | D | 0.66* | 0.73 | 0.67 | 0.46* | 1.00 | 1.00 | 0.91 | 1.00 | 0.15 | 0.11 |
| cs_13 | D | 1.00 | 1.00 | 1.00 | 0.78 | 1.00 | 1.00 | 1.00 | 1.00 | 0.14 | 0.72 |
| cs_18 | D | 0.99 | 0.99 | 0.99 | 0.97 | 0.99 | 0.99 | 0.98 | 0.99 | – | 0.97 |
| cs_19 | D | 0.98 | 0.98 | 0.98 | 0.53 | 0.98 | 0.97 | 0.94 | 0.96 | 0.11 | 0.93 |

* One invalid output among the three runs.

### Table A3: Main results under the ground truth of release v2.0.1 and under the corrected ground truth

| Model | Dev. all, F s-n | Dev. dim., F s-n | Dev. dim., F al. | Dev. undim., F s-n | Case, F al. |
|---|---|---|---|---|---|
| Claude Opus 5.5 | 0.406 → 0.507 | 0.678 → 0.771 | 0.486 → 0.580 | 0.280 → 0.386 | 0.897 |
| Claude Fable 5.2 | 0.413 → 0.529 | 0.667 → 0.772 | 0.578 → 0.683 | 0.296 → 0.417 | 0.932 |
| Claude Sonnet 5.5 | 0.422 → 0.487 | 0.573 → 0.679 | 0.398 → 0.504 | 0.352 → 0.398 | 0.729 |
| Claude Haiku 5.5 | 0.433 → 0.530 | 0.684 → 0.790 | 0.357 → 0.463 | 0.317 → 0.410 | 0.615 |
| GPT-6.2 Astra | 0.407 → 0.541 | 0.658 → 0.765 | 0.665 → 0.772 | 0.291 → 0.438 | 0.947 |
| GPT-6.2 Sol | 0.395 → 0.527 | 0.658 → 0.765 | 0.665 → 0.772 | 0.274 → 0.418 | 0.930 |
| Gemini 4 Argon | 0.425 → 0.550 | 0.682 → 0.789 | 0.512 → 0.619 | 0.307 → 0.439 | 0.929 |
| Gemini 3.8 Flash | 0.486 → 0.604 | 0.695 → 0.801 | 0.670 → 0.776 | 0.389 → 0.512 | 0.926 |
| CAD-Coder, as released | 0.078 → 0.079 | 0.087 → 0.087 | – | 0.073 → 0.075 | – |
| Constant box | 0.185 → 0.161 | 0.156 → 0.157 | 0.126 → 0.121 | 0.199 → 0.163 | 0.080 |
| Ground-truth-extent box | 0.407 → 0.413 | 0.326 → 0.333 | 0.326 → 0.334 | 0.445 → 0.450 | 0.576 |
