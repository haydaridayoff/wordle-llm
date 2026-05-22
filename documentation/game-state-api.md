# Game State API

Path: `wordle/api.py`

## Overview

Bridge layer between the core game logic and external consumers (CLI, LLM, etc.). Provides a session-based interface with serializable state.

## Classes

### `GameState`

Immutable snapshot of a single game round.

| Attribute | Type | Description |
|---|---|---|
| `round` | int | Current round number (1-based) |
| `total_rounds` | int | Total number of rounds in the session |
| `guesses` | list | List of feedback lists, each feedback is `list[tuple[str, Status]]` |
| `remaining_attempts` | int | Guesses left before losing |
| `won` | bool | Whether the round has been won |
| `lost` | bool | Whether the round has been lost |
| `over` | bool | Whether the round is finished |

**`to_dict() -> dict`**: Serializes state to a JSON-compatible dict:

```json
{
  "round": 1,
  "total_rounds": 10,
  "guesses": [
    [
      {"letter": "c", "status": "correct"},
      {"letter": "r", "status": "correct"},
      ...
    ]
  ],
  "remaining_attempts": 4,
  "won": false,
  "lost": false,
  "over": false
}
```

### `WordleSession`

Orchestrates a full game session across all words in the word list.

| Method / Property | Description |
|---|---|
| `__init__()` | Loads word list, initializes state |
| `start_round() -> GameState or None` | Begins the next round. Returns `None` if all rounds done. |
| `submit_guess(word) -> (Feedback, GameState)` | Submit a guess for the current round. Returns feedback list and updated state. Auto-advances to next round on win/loss. |
| `get_state() -> GameState or None` | Returns current state without submitting a guess. |
| `is_done -> bool` | True when all rounds completed |
| `current_round -> int` | Current round number (1-based) |
| `score -> int` | Number of rounds won so far |

## LLM Integration

The API is designed for LLM consumption:

1. Call `start_round()` to begin. The LLM receives the `GameState` dict with empty guesses and 6 attempts.
2. LLM decides on a word and calls `submit_guess(word)`. The response includes feedback (per-letter status) and updated state.
3. Repeat until `over` is true.
4. Call `start_round()` again for the next word.
5. Repeat until `is_done` is true.

## Error Handling

- `submit_guess()` raises `RuntimeError` if no active round or round is already over
- `submit_guess()` raises `ValueError` if the guess is not 5 alphabetic characters
