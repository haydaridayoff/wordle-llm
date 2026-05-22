# CLI Interface

Path: `wordle/cli.py`

## Overview

Terminal-based UI for playing Wordle. Entry point registered as `wordle` console script in `pyproject.toml`.

## Usage

```bash
python -m wordle.cli
```

Or after installing:
```bash
wordle
```

## Game Flow

1. All words from `data/words.txt` are loaded as answers in order.
2. For each word, the player gets up to 6 attempts to guess it.
3. After each guess, feedback is shown with symbols.
4. After all words are played, a final score is displayed.

## Feedback Symbols

| Symbol | Meaning |
|---|---|
| `✓` (checkmark) | Correct letter in correct position |
| `~` (tilde) | Correct letter in wrong position |
| `✗` (X mark) | Letter not in the word |

## Input Rules

- Any 5-letter alphabetic word is accepted
- Non-alphabetic or wrong-length inputs are rejected with a prompt to retry
- Case-insensitive

## Logging

Path: `saved-log/` at project root.

Each session creates one CSV file named `HH-MM-DD-MM-YYYY.csv`.

CSV columns:

| Column | Description |
|---|---|
| `round` | Round number (1-based) |
| `word` | The answer word for that round |
| `guesses` | Number of guesses used (6 if lost) |
| `result` | `"win"` or `"lose"` |

A row is appended immediately after each round completes.
