# Test Suite

Path: `tests/test_game.py`

## Overview

Unit tests for the `WordleGame` class using pytest. Does not test CLI or API.

## Running

```bash
python -m pytest tests/ -v
```

## Test Classes

### `TestGuess`

| Test | What it verifies |
|---|---|
| `test_all_correct` | All 5 letters match the answer exactly |
| `test_mixed_feedback` | Mix of absent, correct, and present statuses |
| `test_duplicate_letters_both_correct` | Identical letters both marked correct |
| `test_guess_letter_shares_none` | No overlapping letters with answer |
| `test_any_five_letter_word_accepted` | Any 5-letter word is accepted (no word list check) |

### `TestWinLoss`

| Test | What it verifies |
|---|---|
| `test_won_on_first_guess` | Correct first guess triggers win immediately |
| `test_lost_after_six_wrong` | 6 wrong guesses triggers loss |
| `test_not_over_during_game` | Game is not over before 6 guesses |
| `test_remaining_attempts_decreases` | Attempt counter decrements correctly |
| `test_cannot_guess_after_game_over` | Game state is terminal after loss |

### `TestInvalidGuesses`

| Test | What it verifies |
|---|---|
| `test_wrong_length_raises` | `ValueError` for non-5-letter input |
| `test_non_alphabetic_raises` | `ValueError` for input with digits |

### `TestGuessesProperty`

| Test | What it verifies |
|---|---|
| `test_guesses_returns_copies` | `guesses()` returns a copy, not the internal list |

### `TestAnswer`

| Test | What it verifies |
|---|---|
| `test_answer_property` | `answer()` returns the correct word |
| `test_answer_normalized` | Answer is normalized to lowercase |
