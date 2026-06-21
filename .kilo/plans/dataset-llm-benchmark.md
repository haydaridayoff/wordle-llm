# Plan: Dataset LLM Benchmark — Full CLI Output

## Goal
Run all 10 benchmark words (5 hardest + 5 easiest from dataset analysis) through the DeepSeek LLM player with **full verbose output** visible (game state, rules, strategy, reasoning, guess/feedback per turn), and produce a clean summary.

To avoid the Windows console Unicode encoding crash (`\u2192` etc.), the plan is:
1. Save the 10 target words in `data/benchmark-words.json`
2. Write a standalone `singlellm_guessing_wordle.py` script that:
   - Reads words from `data/benchmark-words.json`
   - Uses `LooseWordleSession` + `SingleLlmPlayer` with `verbose=True`
   - Wraps stdout with `sys.stdout.reconfigure(encoding='utf-8', errors='replace')` as first line
3. The user runs it directly with `python singlellm_guessing_wordle.py`

## Files to create/modify

### New: `data/benchmark-words.json`
```json
["juzzy", "parer", "mummy", "verve", "fuzzy", "plate", "chase", "plain", "thank", "trade"]
```
Comment: dataset says JAZZY but word list uses "juzzy" — use dataset spelling.

### New: `singlellm_guessing_wordle.py` (at project root)
A self-contained runner script that:
- Reconfigures stdout to UTF-8 with `errors='replace'` (survives any Unicode chars) — **must be first executable line**
- Loads words from `data/benchmark-words.json`
- Imports `LooseWordleSession` from `wordle.api`, `SingleLlmPlayer` from `wordle.single_llm_player`, `create_deepseek_single` from `wordle.llm_callables`
- Sets `verbose=True`, `use_cot=True`, `use_expert=True`, `valid_words=None`
- Iterates through all 10 words in a direct loop (NOT via `run_specific_words` from `test_play.py`), printing full prompt, reasoning, guess/feedback per turn
- After completion, prints a summary table of win/lose + guess count per word

### Modify: `wordle/single_llm_player.py`

**Change 1 — Disable validation when `valid_words=None`** (line 21-23):
Treat `valid_words=None` as "no validation" (matching `LooseWordleSession` / `WordleGame` semantics), instead of falling back to `valid_word_set()`:

```python
self._valid_words = valid_words  # None means no validation
```

This is required because `LooseWordleSession` passes `valid_words=None` to `WordleGame`, disabling game-level validation — but `SingleLlmPlayer` had its own validation layer that would still block guesses (e.g., "jumpy", "fuzzy" are not in the official word list but are valid 5-letter words the LLM might guess). Without this fix, the LLM loop gets stuck re-proposing the same guess that passes the `len(5)/isalpha` check but fails the word-list check, with no progress.

**Change 2 — Add visible error output when a guess is rejected** (lines 52-70):
When a guess fails validation (wrong length, not in word list, or API value error), print a red error message so the user can see why the LLM's guess was rejected. Use ANSI escape codes for red text — no new dependencies needed, works on Windows Terminal / VS Code / PowerShell 7+.

The three rejection sites:
- **Line 52-56**: `len(guess) != 5 or not guess.isalpha()` → red `"  [INVALID] Guess not 5 letters: {guess}"`
- **Line 58-62**: `guess not in self._valid_words` → red `"  [INVALID] '{guess}' not in word list"`
- **Line 66-70**: `ValueError` from `submit_guess` → red `"  [INVALID] {error_message}"`

ANSI red: `\033[91m...\033[0m`

### Delete: `_run_benchmark.py`
Temp helper from previous session — superseded by the new runner.

## Test output findings (applied to plan)

The test run of JUZZY revealed two issues:

**Issue 1 — Guess validation loop (`single_llm_player.py`)**:
The LLM repeatedly guessed "jumpy" but it was rejected by `valid_word_set()` validation. The prompt replayed the same state indefinitely with no progress. Fix: change `SingleLlmPlayer.__init__` so `valid_words=None` disables validation (matching `LooseWordleSession`/`WordleGame` semantics).

**Issue 2 — Result tracking (runner script)**:
The monkey-patching approach for result tracking was fragile and incorrect. Fix: use a direct loop instead of `run_specific_words`:
1. Create a fresh `LooseWordleSession` per word (with `answer_count=1, words=[word]`)
2. Create a fresh `SingleLlmPlayer` per word
3. Call `player.run()` directly
4. Read `session._game.is_won()` and `len(session._game.guesses())` after each word
5. Collect results in a list, print summary at the end

This avoids depending on `test_play.run_specific_words` entirely, making the runner fully self-contained.

## Implementation order
1. Create `data/benchmark-words.json` — **DONE**
2. Modify `wordle/single_llm_player.py`:
   - Change line 21-23 so `valid_words=None` means no validation
   - Add red ANSI error messages at all 3 guess-rejection sites (invalid length, not in word list, ValueError)
3. Create `singlellm_guessing_wordle.py` with direct-loop approach (no monkey-patch, no `run_specific_words`)
4. Delete `_run_benchmark.py` — **DONE**
5. Verify it runs with `python singlellm_guessing_wordle.py`
