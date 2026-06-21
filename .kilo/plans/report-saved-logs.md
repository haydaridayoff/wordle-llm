# Plan: Per-Word JSON Log Files

## Objective
Replace the session-based CSV logging with per-word JSON log files. Each log file has the word and timestamp in the filename. One session = one word.

## Key Change: One session = one word
- `WordleSession(answer_count=1)` per word — clean 1:1 mapping
- Each log file corresponds to exactly one word
- Outer loop in test_play.py controls how many words to run

## New Log Format: JSON (replaces CSV)
When a round ends (win or lose), write a JSON file to `saved-log/`:

**Filename:** `{word}-{YYYY-MM-DD}_{HHMMSS}.json`
- e.g. `crane-2026-06-21_093245.json`
- Uses the answer word and the timestamp (with seconds) when the round ended
- Seconds precision avoids collisions when multiple words end in the same minute

**Content:**
```json
{
  "word": "crane",
  "date": "2026-06-21",
  "time": "09:32",
  "result": "win",
  "guesses": 3,
  "session_id": "a1b2c3d4..."
}
```

## Changes Needed

### `wordle/api.py`
- Replace `_log_round()` CSV writing with JSON writing
- `submit_guess()` writes `{word}-{date}_{time}.json` when round ends, using `"%H%M%S"` for the time component to avoid filename collisions
- `_write_log()` uses `"w"` mode (safe since each session has exactly one round)
- Remove `csv` import, remove CSV-related fields
- Session filename / `log_path` becomes the JSON path

### `wordle/llm_player.py`
- `run()` creates `WordleSession(answer_count=1)` and plays one word
- Returns score and the log path

### `wordle/single_llm_player.py`
- Same: `run()` plays one word with a fresh session

### `wordle/agent_player.py`
- Same: `run()` plays one word with a fresh session

### `test_play.py`
- Add `run_many_words()` helper that loops: per word → `WordleSession(1)` → player → `player.run()`
- Print session_id, log path per word

## Running Many Words
```python
def run_many_words(player_factory, word_count=200):
    for i in range(word_count):
        session = WordleSession(answer_count=1)
        player = player_factory(session)
        player.run()   # logs crane-2026-06-21_0931.json
```
Each word gets its own JSON file with the word in the name and the exact time it was solved/failed. Seconds precision in the timestamp prevents collisions between words solved in the same minute.

## Files to modify
- `wordle/api.py` — replace CSV with JSON logging
- `wordle/llm_player.py` — single-word session per run
- `wordle/single_llm_player.py` — single-word session per run
- `wordle/agent_player.py` — single-word session per run
- `test_play.py` — add multi-word orchestration helpers
