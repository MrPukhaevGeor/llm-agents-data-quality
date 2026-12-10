# Statistical tests

Fisher's exact test (two-sided) for proportions; Holm correction within each batch. Wilson 95% intervals. Paired accuracy differences with 10,000 bootstrap resamples.

## Batch A (API), 160 runs

| Comparison | Group A | Group B | Fisher p | Holm p |
|---|---|---|---|---|
| Imputation in final code: missing values vs clean | 25/40 (62%, CI 47–76%) | 32/44 (73%, CI 58–84%) | 0.36 | 0.36 |
| Invalid prediction format on credit: execution feedback vs critic | 20/20 (100%, CI 84–100%) | 0/12 (0%, CI 0–24%) | 4.4e-09 | 8.9e-09 |

Accuracy change vs clean, paired by dataset, mode and seed (percentage points, mean and 95% bootstrap CI):

- missing: -0.41 pp [-1.31, +0.25], n = 21 pairs
- duplicates: -0.33 pp [-0.81, -0.00], n = 17 pairs
- leak: +11.49 pp [+11.10, +11.88], n = 19 pairs

## Batch B (Claude Code), seeds [0, 1, 2], 144 runs

| Comparison | Group A | Group B | Fisher p | Holm p |
|---|---|---|---|---|
| Leak reliance: data critic vs code-only critic | 0/12 (0%, CI 0–24%) | 12/12 (100%, CI 76–100%) | 7.4e-07 | 2.2e-06 |
| Leak reliance: data critic vs all other conditions | 0/12 (0%, CI 0–24%) | 37/37 (100%, CI 91–100%) | 1.1e-11 | 5.4e-11 |
| Critic names `_leak` at step 1: data critic vs code-only critic | 18/18 (100%, CI 82–100%) | 0/18 (0%, CI 0–18%) | 2.2e-10 | 8.8e-10 |
| Failed final program: data critic vs execution feedback | 14/36 (39%, CI 25–55%) | 0/36 (0%, CI 0–10%) | 2.5e-05 | 2.5e-05 |
| Failed final program: no feedback vs execution feedback | 15/36 (42%, CI 27–58%) | 0/36 (0%, CI 0–10%) | 9.6e-06 | 1.9e-05 |

Accuracy change under the leak, paired by dataset and seed (percentage points, mean and 95% bootstrap CI):

- none: +12.7 pp [+7.3, +19.1], n = 7 pairs
- exec: +10.2 pp [+7.7, +13.3], n = 14 pairs
- critic: +12.9 pp [+8.6, +17.3], n = 12 pairs
- critic_data: -0.3 pp [-2.3, +1.2], n = 8 pairs
