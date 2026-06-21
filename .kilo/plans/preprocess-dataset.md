# Plan: Preprocess dataset.json in Jupyter notebook

## Objective
Populate the empty `analysis/dataset-prepocessing.ipynb` notebook with code that reads `data/dataset.json`, computes difficulty for each puzzle, and outputs 5 hardest and 5 easiest wordle words.

## Difficulty metric
- `individual` array has 6 elements (guess 1-6 percentages, 0-100 scale)
- **Easy** = high `individual[0] + individual[1] + individual[2]` (solved in ≤3 guesses)
- **Hard** = low sum of first 3 elements (most players need 4+ guesses)

## Filtering rules
Skip any entry that:
- Is missing `individual` field
- Has all-zero `individual` array (placeholder data, like #620 MOOSE with `[0,0,0,0,0,0]`)
- Has `sample` missing, 0, or falsy (no real player data)

## Implementation
Write cells into `analysis/dataset-prepocessing.ipynb` that:
1. Import json
2. Load and parse `data/dataset.json`
3. Filter out bad entries
4. Compute `early_guess_pct = sum(ind[0:3])` as difficulty score (higher = easier)
5. Sort ascending — hardest first
6. Display top 5 hardest and top 5 easiest with: word, puzzle number, early_guess_pct, sample size, and the individual array

## Output format (Markdown in notebook output)
```
=== 5 HARDEST WORDS (lowest solve rate in ≤3 guesses) ===
1. PARER (#454) - early_guess_pct=3.0, sample=448820, individual=[0,1,2,8,12,18]
...

=== 5 EASIEST WORDS (highest solve rate in ≤3 guesses) ===
1. SLATE (#548) - early_guess_pct=51.0, sample=667908, individual=[4,11,36,31,13,4]
...
```
