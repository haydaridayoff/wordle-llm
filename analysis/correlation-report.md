# Correlation Report: LLM Difficulty vs Human Dataset

## Goal

Measure how well LLM (DeepSeek) Wordle performance correlates with human difficulty using Pearson correlation across 10 benchmark words. Human metrics are extracted from `data/dataset.json` (1,332 puzzles, ~450K–1.8M samples per word). LLM metrics are from 5 runs per word via `singlellm_guessing_wordle.py`.

## Metrics

### Human metrics — derived from `data/dataset.json`

Each entry in the dataset contains an `individual` array with 6 percentage values representing the distribution of guess counts across all human players. For example, Wordle #712 (JAZZY):

```
"individual": [0, 1, 1, 8, 28, 40]
```

| Index | Guess # | % of players | Cumulative |
|-------|---------|-------------|------------|
| 0     | 1       | 0%          | 0% |
| 1     | 2       | 1%          | 1% |
| 2     | 3       | 1%          | 2% |
| 3     | 4       | 8%          | 10% |
| 4     | 5       | 28%         | 38% |
| 5     | 6+      | 40%         | 78% |

From this raw distribution, two metrics are computed:

- **`early_guess_pct`** = `sum(individual[0:3])` — the percentage of players who solved the word in ≤3 guesses. A higher value means the word was easier (more players solved it quickly). For JAZZY: `0 + 1 + 1 = 2%`.

- **`fail_rate`** = `individual[5]` — the percentage of players who failed entirely (never solved the word). A higher value means the word was harder. For JAZZY: `40%`.

For reference, PLATE (#670) has `individual = [1, 22, 39, 26, 9, 2]`, giving `early_guess_pct = 1 + 22 + 39 = 62%` and `fail_rate = 2%` — confirming it as an easy word.

The dataset contains 1,332 puzzles with 450K–1.8M human players per word. The 10 benchmark words are looked up by `answer` field via a case-insensitive mapping (e.g. LLM `juzzy` → dataset `JAZZY`, same puzzle #712).

### LLM metrics — computed from 5 runs per word

| Metric | Formula |
|--------|---------|
| mean_guesses | Average guess count across 5 runs |
| win_rate | Wins ÷ 5 (0.0–1.0) |
| DI | 0.5 × (1 − win_rate) + 0.5 × (mean_guesses ÷ 6) |

## Correlation Matrix

| LLM metric | Human metric | Pearson r | p-value | Significant (p<0.05) |
|------------|-------------|-----------|---------|----------------------|
| mean_guesses | early_guess_pct | −0.950 | 0.000026 | YES |
| mean_guesses | fail_rate | +0.897 | 0.000441 | YES |
| win_rate | early_guess_pct | +0.782 | 0.007562 | YES |
| win_rate | fail_rate | −0.778 | 0.008046 | YES |
| DI | early_guess_pct | −0.875 | 0.000926 | YES |
| DI | fail_rate | +0.853 | 0.001721 | YES |

**All 6 correlations are statistically significant (p < 0.01).** With n=10, the threshold for significance at p<0.05 is |r| > ~0.632.

## Scatter Plots

Three scatter plots with best-fit lines are saved in `figures/`:

1. `figures/correlation-mean-guesses-vs-early-guess-pct.png` — LLM mean guesses vs human early solve rate (negative correlation, r=−0.950)
2. `figures/correlation-di-vs-fail-rate.png` — LLM DI vs human fail rate (positive correlation, r=+0.853)
3. `figures/correlation-di-vs-early-guess-pct.png` — LLM DI vs human early solve rate (negative correlation, r=−0.875)

## Key Findings

1. **LLM mean_guesses is the strongest predictor** of human difficulty (|r|=0.950 with early_guess_pct, |r|=0.897 with fail_rate). Words that take the LLM more guesses are overwhelmingly the same words humans find hardest.

2. **The Difficulty Index (DI) correlates strongly** with both human metrics (r=−0.875 with early_guess_pct, r=+0.853 with fail_rate), confirming DI is a valid proxy for word difficulty.

3. **Win rate alone is also significant** (r=+0.782 with early_guess_pct, r=−0.778 with fail_rate), but weaker than the other two LLM metrics, likely because win rate is coarser (only 6 possible values across 5 runs).

4. **All 6 correlations are in the expected direction**: harder words for humans (low early solve rate, high fail rate) correspond to higher LLM mean guesses, lower LLM win rate, and higher LLM DI.

## Implications

- The LLM is a **very good proxy for human difficulty** on this word set. The strong negative correlation between LLM mean guesses and human early solve rate (r=−0.950) indicates the LLM's guess count is an excellent predictor of how hard humans find a word.
- The DI threshold of 0.5 perfectly separates the hard word group (juzzy, parer, mummy, verve, fuzzy; DI > 0.75) from the easy group (DI < 0.44), matching human difficulty groupings perfectly.
- With n=10 and all correlations significant at p<0.01, these results are robust despite the small sample size.

## Data Files

- Correlation matrix CSV: `tables/correlation-matrix.csv`
- Merged LLM + human data: `tables/correlation-merged-data.csv`
- Correlation notebook: `analysis/correlation-analysis.ipynb`
