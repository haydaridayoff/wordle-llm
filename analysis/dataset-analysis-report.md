# Wordle Dataset Analysis Report

## Source
- File: `data/dataset.json`
- Total entries: 1,332 (Wordle #419 to #1827, Aug 2022 – Jun 2026)
- After filtering: 1,330 (2 placeholder entries removed)

## Filters Applied
- Removed entries with `sample` = 0 or missing (no real player data)
- Removed entries with all-zero `individual = [0,0,0,0,0,0]` (placeholder/unreleased puzzles)
- Removed entries missing `individual` field

## Difficulty Metric
- `early_guess_pct = sum(individual[0:3])` — percentage of players who solved in ≤3 guesses
- **Higher score = easier word** (more players solved quickly)
- **Lower score = harder word** (fewer players solved in ≤3 tries)

## Results

### 5 Hardest Words (lowest solve rate in ≤3 guesses)

| Rank | Word | # | early_guess_pct | Sample | Individual |
|------|------|---|-----------------|--------|------------|
| 1 | JAZZY | #712 | 2 | 665,632 | [0, 1, 1, 8, 28, 40] |
| 2 | PARER | #454 | 3 | 448,820 | [0, 1, 2, 8, 12, 18] |
| 3 | MUMMY | #491 | 3 | 670,759 | [0, 1, 2, 11, 27, 34] |
| 4 | VERVE | #795 | 3 | 1,323,595 | [0, 0, 3, 15, 37, 31] |
| 5 | FUZZY | #1350 | 3 | 1,788,967 | [0, 1, 2, 15, 35, 33] |

### 5 Easiest Words (highest solve rate in ≤3 guesses)

| Rank | Word | # | early_guess_pct | Sample | Individual |
|------|------|---|-----------------|--------|------------|
| 1 | PLATE | #670 | 62 | 664,776 | [1, 22, 39, 26, 9, 2] |
| 2 | CHASE | #1363 | 60 | 1,786,789 | [1, 19, 40, 28, 9, 2] |
| 3 | PLAIN | #1469 | 59 | 1,786,092 | [1, 13, 45, 31, 8, 1] |
| 4 | THANK | #1195 | 59 | 1,776,001 | [0, 14, 45, 32, 7, 1] |
| 5 | TRADE | #870 | 59 | 1,607,128 | [1, 16, 42, 28, 10, 2] |

## Observations
- The hardest word **JAZZY (#712)** has only **2%** of players solving in ≤3 guesses, with **40%** failing entirely (guess 6+).
- **PLATE (#670)** is the easiest with **62%** solving in ≤3 guesses, nearly all solved by guess 4.
- Double-letter and unusual-letter words (JAZZY, MUMMY, VERVE, FUZZY) dominate the hardest list.
- Common consonant-vowel pattern words (PLATE, CHASE, PLAIN) dominate the easiest list.
