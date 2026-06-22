# Plan: Reliability Analysis + Difficulty Index + Human Correlation

## Current State

- **`analysis/reliability-analysis.ipynb`**: populated and working (17 cells) - computes stability, DI, produces markdown tables + PNG figures. Already has persistent data in `analysis/persistent/group-stats.json`.
- **`analysis/benchmark-report.md`**: populated but needs updating with CSV references and correlation results.
- **`analysis/tables/`**: contains `stability-table.md` and `di-table.md` (with predicted/actual difficulty + differs columns).
- **`analysis/figures/`**: contains `stability-bar.png`, `di-bar.png`, `mean-guesses-bar.png`.
- **`analysis/persistent/`**: contains `group-stats.json`.
- **`data/dataset.json`**: full human Wordle dataset with `individual` guess distributions per word.
- **`analysis/dataset-analysis-report.md`**: human difficulty analysis for the 10 benchmark words.
- **scipy** and **numpy** both available.

## Tasks

### 1. Add CSV exports to `analysis/reliability-analysis.ipynb`

Add `pandas.DataFrame.to_csv()` calls alongside each `to_markdown()` call, saving to `analysis/tables/`. Files:
- `analysis/tables/stability-table.csv`
- `analysis/tables/di-table.csv`

The stability CSV should include the group rows (same as markdown). The DI CSV should be the full table with `Predicted diff.`, `Actual diff.`, and `Differs` columns (without markdown bold formatting — just plain CSV).

### 2. Create `analysis/correlation-analysis.ipynb` — New notebook

**Data sources:**
- LLM data from `saved-log/*.json` (loaded same way as reliability notebook)
- Human dataset data from `data/dataset.json` (extract per-word `individual` distributions)
- Hard grouping from `analysis/dataset-analysis-report.md` (already baked into logic)

**Human metrics per word (from dataset.json):**
- `early_guess_pct = sum(individual[0:3])` — % solved in ≤3 guesses (higher = easier)
- `fail_rate = individual[5]` — % failed entirely (higher = harder)
- `mean_human_guesses = weighted average of individual distribution` — average guesses for humans

**LLM metrics per word:**
- `win_rate` (0.0–1.0)
- `mean_guesses` (average across 5 runs)
- `DI` (Difficulty Index)

**Correlation analyses:**

1. **Pearson correlation: LLM mean_guesses vs human early_guess_pct**
   - Hypothesis: LLM mean guesses should negatively correlate with human early solve rate
   - Compute `scipy.stats.pearsonr()` and print r and p-value
   - Scatter plot: x = human early_guess_pct, y = LLM mean_guesses, label each point with word name

2. **Pearson correlation: LLM DI vs human fail_rate**
   - Hypothesis: LLM DI should positively correlate with human fail rate
   - Compute `pearsonr()`, print r and p-value
   - Scatter plot: x = human fail_rate, y = LLM DI, label each point

3. **Pearson correlation: LLM DI vs human early_guess_pct**
   - Hypothesis: LLM DI should negatively correlate with human early solve rate
   - Compute `pearsonr()`, print r and p-value

4. **Table output:** correlation matrix of all 6 metrics (3 LLM × 2 human), saved as CSV to `analysis/tables/correlation-matrix.csv`

5. **Summary printout:** which correlations are statistically significant (p < 0.05)

**Sections:**
- Section A: Load LLM data + compute LLM metrics (reuse logic from reliability notebook)
- Section B: Load human dataset data and compute per-word human metrics
- Section C: Merge LLM and human data into a single DataFrame
- Section D: Compute Pearson correlations with scatter plots
- Section E: Export CSV tables and report findings

**No hardcoded values** — everything computed from raw data.

### 3. Create `analysis/correlation-report.md` — Written report

A markdown report that:
- States the goal: measure how well LLM performance correlates with human difficulty
- Presents the correlation table (Pearson r and p-values for each pair)
- States which correlations are significant
- Includes scatter plot references to `analysis/figures/`
- Discusses implications (e.g., "LLM agrees with humans on which words are hard, but the exact ordering differs")
- Conclusions about whether LLM is a good proxy for human difficulty

**No hardcoded values** — must reference figures and CSV files.

### 4. Update `analysis/benchmark-report.md`

Minor update: add references to the CSV files and the correlation analysis notebook/report.

### 5. Update `analysis/reliability-analysis.ipynb` cell 7 (stability table regeneration)

Add CSV export alongside the existing markdown export for the regenerated table with group rows.

## Implementation Order

1. Update `analysis/reliability-analysis.ipynb` — add CSV exports (both stability + DI cells)
2. Create `analysis/correlation-analysis.ipynb` with all 5 sections
3. Run correlation notebook to verify output
4. Write `analysis/correlation-report.md` based on notebook output
5. Update `analysis/benchmark-report.md` with CSV/correlation references
6. Verify all notebooks run without errors

## Design Decisions

- **Pearson correlation** is appropriate: both human and LLM metrics are continuous/normal-ish with small sample (n=10). Spearman could also work but Pearson is more standard for this type of comparison.
- **Correlation matrix**: 3 LLM metrics × 2 human metrics = 6 pairs. Full matrix is overkill but useful for completeness.
- **Scatter plots**: one per relationship, saved as PNG. Each point labeled with word name for easy identification.
- **No hardcoding**: all human dataset values extracted from `dataset.json` by word name lookup during notebook execution.
- **CSV format**: plain UTF-8 CSV without markdown formatting, compatible with Word's table import.
