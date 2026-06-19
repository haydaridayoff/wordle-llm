# New Single-LLM Architecture

## Goal
Create a new, simpler Wordle LLM player architecture that uses a **single LLM callable** (no multi-agent debate). The player assembles a clean structured prompt with modular sections and a readable game state format, then passes it to the callable.

This lives **alongside** the existing `AgentPlayer` and `LlmPlayer` — no existing code is modified.

## Architecture Overview

### Prompt Structure (3 Sections)

```
=== GAME RULES ===
(always included — Wordle rules, feedback types, duplicate handling, 6 attempts)

=== ADDITIONAL STRATEGIES ===
(optional — chain-of-thought reasoning instructions, step-by-step guidance)

=== ADDITIONAL STRATEGIES+ ===
(optional — expert-level strategy, letter frequency analysis, positional insights)
```

### Game State Format (for the prompt body)

Convert `GameState` into a compact, LLM-friendly format:

```
Previous guesses:
1. [C, R, A, N, E] -> C:[absent] R:[present] A:[present] N:[absent] E:[absent]
2. [S, A, L, E, T] -> S:[absent] A:[correct] L:[absent] E:[absent] T:[present]

Remaining attempts: 4
```

Key design choices:
- Letters formatted as `[C, R, A, N, E]` (space-separated inside brackets) to avoid tokenization issues with bare comma-separated letters
- Feedback per letter in bracket format: `C:[absent]`
- No JSON or nested dict — flat text the LLM can parse easily
- Only previous guesses with feedback, remaining attempts — nothing else

### Callable Contract

```python
Callable[[str], tuple[str, str]]
```

- Input: fully assembled prompt string (game rules + optional strategies + game state)
- Output: `(guess: str, reasoning: str)` — a single 5-letter word and the full LLM response text
- Same validation (length, alphabetic, valid word set) as `LlmPlayer`

## New Files

| File | Purpose |
|---|---|
| `wordle/single_llm_player.py` | New player class `SingleLlmPlayer` |
| `wordle/prompt_builder.py` | `build_prompt()` — assembles the 3-section prompt + rendered game state |
| `wordle/state_renderer.py` | `render_game_state()` — converts `GameState` to the compact text format |

### `wordle/prompt_builder.py`

```python
GAME_RULES = """=== GAME RULES ===
You are playing Wordle. The rules:
- A secret 5-letter word has been chosen. You must guess it in 6 attempts.
- After each guess, each letter receives feedback:
    - "correct" (green): the letter is in the correct position.
    - "present" (yellow): the letter is in the word but in a different position.
    - "absent" (gray): the letter is not in the word.
- Each guess must be a valid 5-letter word.
- If a letter appears multiple times in a guess, it may be marked "absent" for
  some occurrences if the answer contains fewer copies of that letter.
"""

CHAIN_OF_THOUGHT = """=== ADDITIONAL STRATEGIES ===
Think step by step:
1. Review the feedback from each previous guess.
2. Identify which letters are eliminated, confirmed, or present but misplaced.
3. List possible words that fit the known constraints.
4. Choose the best next guess that maximizes information gain.
5. Output your final guess as a single 5-letter word.
"""

EXPERT_STRATEGY = """=== ADDITIONAL STRATEGIES+ ===
Expert-level guidance:
- Prioritize words with common vowels (A, E, I, O, U) and frequent consonants (S, T, R, N, L).
- Avoid reusing eliminated letters.
- Use feedback to narrow down positions — a "present" letter should be tried in different positions.
- When multiple candidates exist, prefer words with no duplicate letters to maximize information.
- Consider the remaining attempt count — be more aggressive early, more conservative late.
"""

STRATEGY_NONE = ""
```

```python
def build_prompt(
    state_dict: dict,
    use_cot: bool = False,
    use_expert: bool = False,
) -> str:
    """Assemble the full prompt string for the LLM callable."""
    ...
```

### `wordle/state_renderer.py`

```python
def render_game_state(state_dict: dict) -> str:
    """Convert game state dict into compact text format.
    
    Input format (from state_dict["guesses"]):
        [[{"letter": "c", "status": "absent"}, ...], ...]
    
    Output format:
        Previous guesses:
        1. [C, R, A, N, E] -> C:[absent] R:[present] A:[present] N:[absent] E:[absent]
        
        Remaining attempts: 4
    """
    ...
```

### `wordle/single_llm_player.py`

```python
class SingleLlmPlayer:
    def __init__(
        self,
        session: WordleSession,
        llm_callable: Callable[[str], tuple[str, str]],
        valid_words: set[str] | None = None,
        use_cot: bool = False,
        use_expert: bool = False,
        verbose: bool = False,
    ) -> None:
        ...
    
    def run(self) -> int:
        """Main game loop.
        
        Per turn:
        1. Build prompt: GAME_RULES + (optional) ADDITIONAL STRATEGIES + (optional) ADDITIONAL STRATEGIES+
        2. Append rendered game state
        3. Call llm_callable(prompt) -> (guess, reasoning)
        4. If verbose, print prompt and reasoning
        5. Validate guess (length, alpha, valid word set)
        6. Submit guess via session
        7. Print feedback
        """
        ...
```

## What NOT to Modify

- `wordle/agent_player.py` — untouched
- `wordle/llm_player.py` — untouched
- `wordle/llm_callables.py` — only update `create_deepseek_single` return value (append reasoning)
- `wordle/strategy.py` — untouched
- `wordle/api.py` — untouched
- `wordle/game.py` — untouched

## Files to Modify

### 1. `wordle/llm_callables.py` — `create_deepseek_single`
Change `single_fn` return from `_extract_guess(content)` to `(_extract_guess(content), content)`.

### 2. `wordle/single_llm_player.py`
- Change `Callable[[str], str]` to `Callable[[str], tuple[str, str]]` in constructor
- Add `verbose: bool = False` parameter
- Change `guess = self._llm(prompt)` to `guess, reasoning = self._llm(prompt)`
- When `verbose`, print prompt and reasoning before the guess line

### 3. `test_play.py`
- Update `run_single_llm_example()` dummy to return `("crane", "Always guess CRANE.")`
- Update `run_single_deepseek_example()` to pass `verbose=True`

### 4. `docs/llm_architecture.md`
- Update callable contract section to document `Callable[[str], tuple[str, str]]`
- Update `SingleLlmPlayer` class docs to include `verbose` param
- Update usage examples to show tuple return

## Test / Verification

Add to `test_play.py`:

```python
def run_single_llm_example() -> None:
    def dummy_llm(prompt: str) -> tuple[str, str]:
        return "crane", "Always guess CRANE."

    session = WordleSession(answer_count=1)
    player = SingleLlmPlayer(session, dummy_llm, verbose=True)
    player.run()
```

Also verify `run_single_deepseek_example()` works with `verbose=True` and a real API key.

## Edge Cases

1. **No previous guesses**: renders `"No previous guesses."` instead of an empty numbered list.
2. **use_cot/use_expert both False**: only GAME RULES + game state. This is the "newbie" mode equivalent.
3. **LLM returns multi-word response**: `_extract_guess` (last 5-letter word via `re.findall`) handles this — reasoning still contains the full response.
4. **Empty response from LLM**: fallback to `"crane"` same as existing factories, reasoning will be the (possibly empty) raw content.
