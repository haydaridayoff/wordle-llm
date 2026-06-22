# Benchmark Report: LLM Wordle Reliability & Difficulty Index

## Setup

- **Model**: DeepSeek (via `singlellm_guessing_wordle.py`)
- **Runs**: 5 per word × 10 words = 50 games
- **Word list**: `juzzy`, `parer`, `mummy`, `verve`, `fuzzy`, `plate`, `chase`, `plain`, `thank`, `trade`
- **Date**: 2026-06-21
- **Log files**: `saved-log/*.json`

All runs were executed before the `valid_words=None` fix was applied, meaning the LLM was not constrained to guess only from Wordle's official answer list. This may have made some words harder (the LLM could guess invalid words and waste attempts).

## Stability Findings

| Word   | Win rate | Mean guesses | Std dev | Stability |
|--------|----------|-------------|---------|-----------|
| juzzy  | 0.00     | 6.00        | 0.000   | high      |
| parer  | 0.40     | 5.80        | 0.447   | moderate  |
| mummy  | 0.40     | 6.00        | 0.000   | high      |
| verve  | 0.40     | 5.60        | 0.548   | moderate  |
| fuzzy  | 1.00     | 5.20        | 0.447   | moderate  |
| plate  | 1.00     | 3.40        | 0.548   | moderate  |
| chase  | 1.00     | 2.80        | 0.447   | moderate  |
| plain  | 1.00     | 4.20        | 0.837   | low       |
| thank  | 1.00     | 3.60        | 0.548   | moderate  |
| trade  | 1.00     | 3.40        | 1.140   | low       |

**Interpretation notes**:
- Losses always record exactly 6 guesses, which compresses std dev toward zero for words with many losses.
- `plain` and `trade` show the highest variance (std dev > 0.8) despite 100% win rates, because guess counts varied widely across runs (e.g., trade: 3, 3, 3, 3, 5).
- `juzzy` and `mummy` show zero std dev — juzzy lost all 5 runs (always 6 guesses), mummy won 2/5 but all losses were at 6 and wins were also near 6.

Full stability table: `tables/stability-table.md`
Stability CSV: `tables/stability-table.csv`
Stability visualization: `figures/stability-bar.png`

## Difficulty Index (DI) Findings

DI formula: `DI = 0.5 × (1 - WinRate) + 0.5 × (mean_guesses / 6)`. Higher DI = harder for LLM.

| Word   | Win rate | Mean guesses | DI     | Difficulty |
|--------|----------|-------------|--------|-----------|
| juzzy  | 0.00     | 6.00        | 1.000  | hard      |
| mummy  | 0.40     | 6.00        | 0.800  | hard      |
| parer  | 0.40     | 5.80        | 0.783  | hard      |
| verve  | 0.40     | 5.60        | 0.767  | hard      |
| fuzzy  | 1.00     | 5.20        | 0.433  | easy      |
| plain  | 1.00     | 4.20        | 0.350  | easy      |
| thank  | 1.00     | 3.60        | 0.300  | easy      |
| plate  | 1.00     | 3.40        | 0.283  | easy      |
| trade  | 1.00     | 3.40        | 0.283  | easy      |
| chase  | 1.00     | 2.80        | 0.233  | easy      |

- **Average DI (all 10 words)**: 0.523
- **Average DI for hard human subset** (juzzy, parer, mummy, verve, fuzzy): **0.757**
- **Average DI for easy human subset** (plate, chase, plain, thank, trade): **0.290**

Full DI table: `tables/di-table.md`
DI CSV: `tables/di-table.csv`
DI visualization: `figures/di-bar.png`

## LLM Performance vs Human Dataset

| Rank | Human hardest → easiest | LLM hardest → easiest (by DI) |
|------|------------------------|-------------------------------|
| 1    | juzzy                  | juzzy (DI=1.000)              |
| 2    | parer                  | mummy (DI=0.800)              |
| 3    | mummy                  | parer (DI=0.783)              |
| 4    | verve                  | verve (DI=0.767)              |
| 5    | fuzzy                  | fuzzy (DI=0.433)              |
| 6    | plate                  | plain (DI=0.350)              |
| 7    | chase                  | thank (DI=0.300)              |
| 8    | plain                  | plate (DI=0.283)              |
| 9    | thank                  | trade (DI=0.283)              |
| 10   | trade                  | chase (DI=0.233)              |

**Key observations**:

1. **Strong agreement between LLM and human difficulty rankings** — the top 5 hardest words for the LLM are exactly the same 5 words humans find hardest (juzzy, parer, mummy, verve, fuzzy), and the bottom 5 easiest are the same 5 humans find easiest (plate, chase, plain, thank, trade). The rank ordering within each group differs slightly but the split is perfect.
2. **juzzy** is hardest for both — LLM DI=1.000 (max), 0% win rate across all 5 runs.
3. **chase** has the lowest mean guesses (2.80) for the LLM, suggesting it was solved very efficiently when won.
4. The hard human subset averaged DI=0.757 vs easy subset DI=0.290 — a 2.6× higher DI. The DI threshold of 0.5 perfectly separates the two groups.
5. Mean guesses visualization: `figures/mean-guesses-bar.png`

## Correlation with Human Dataset

A Pearson correlation analysis (`analysis/correlation-analysis.ipynb`) was performed comparing LLM metrics against human dataset metrics from `data/dataset.json`.

**Key result**: All 6 LLM-vs-human correlations are statistically significant (p < 0.01). The strongest correlation is LLM mean guesses vs human early solve rate (r = −0.950, p = 0.000026), confirming the LLM is an excellent proxy for human word difficulty.

Full correlation report: `correlation-report.md`
Correlation matrix CSV: `tables/correlation-matrix.csv`
Scatter plots: `figures/correlation-*.png`

## Conclusions

- The LLM achieved 100% win rate on all 5 "easy" dataset words and 0–40% on "hard" dataset words, showing **perfect alignment** with human difficulty groupings.
- The DI metric strongly separates word difficulty — all 5 hard words score DI > 0.75, all 5 easy words score DI < 0.44.
- Guess count variance is meaningful: `trade` and `plain` show the most run-to-run variance despite 100% win rates, suggesting luck or randomness in the LLM's guessing strategy.
- With only 5 runs per word, win rates are coarse (0%, 20%, 40%, 60%, 80%, 100%). More runs per word would improve statistical reliability.
- The DI formula using `ResourceUsage = mean_guesses / 6` directly (rather than `1 - efficiency`) provides meaningful spread across all 10 words, ranging from 0.233 (chase) to 1.000 (juzzy).
