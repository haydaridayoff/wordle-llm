# Wordle Game Module

Path: `wordle/game.py`

## Overview

Core game logic implementing a Wordle-like word-guessing engine. No external dependencies.

## Classes

### `WordleGame`

Represents a single round of Wordle where a player guesses a hidden 5-letter word.

| Method / Property | Description |
|---|---|
| `__init__(answer: str)` | Sets the target word (case-insensitive, stored lowercase) |
| `guess(word: str) -> list[tuple[str, Status]]` | Submit a 5-letter guess. Returns list of `(letter, status)` tuples. Raises `ValueError` on invalid input. |
| `is_won() -> bool` | True if the last guess matched the answer |
| `is_lost() -> bool` | True if 6 guesses used without winning |
| `is_over() -> bool` | True if won or lost |
| `remaining_attempts -> int` | Guesses remaining (starts at 6) |
| `guesses() -> list` | Returns a copy of all guess results so far |
| `answer() -> str` | Returns the hidden answer word |

## Constants

- `MAX_ATTEMPTS = 6`
- `Status = Literal["correct", "present", "absent"]`

## Duplicate Letter Algorithm

Two-pass approach:

1. First pass: mark exact positional matches as `correct`, consume those positions in the answer.
2. Second pass: for remaining letters, mark as `present` if the letter exists in any unconsumed answer position. Consume that position.

This prevents extra duplicate letters from being over-counted (e.g. guessing "aaaaa" against "crane" marks only one "a" as `correct`, the rest as `absent`).

## Validation

- Guess must be exactly 5 characters
- Guess must contain only alphabetic characters
- No external word list validation
