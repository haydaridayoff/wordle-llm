# LLM Player Architecture

## Overview

The LLM Player subsystem enables programmatic (non-interactive) play of Wordle
sessions. An external callable — typically wrapping an LLM API — receives the
game state as a dictionary and returns a guess string. The `LlmPlayer` class
orchestrates rounds, validates guesses, provides feedback, and enforces an
invalid-guess limit.

## Key Files

| File | Role |
|---|---|
| `wordle/llm_player.py` | `LlmPlayer` class — the main player loop |
| `wordle/api.py` | `WordleSession`, `GameState` — session management and state serialization |
| `wordle/game.py` | `WordleGame` — core game logic and duplicate-letter feedback |
| `test_play.py` | `run_llm_example()` — reference usage of `LlmPlayer` with a dummy callable |

## `llm_callable` Contract

```python
Callable[[dict], str]
```

The callable receives a dictionary produced by `GameState.to_dict()` and must
return a single 5-letter alphabetic word (lowercased by the player loop).

### Input Dictionary (`GameState.to_dict()`)

```python
{
    "round": int,               # 1-based round number
    "total_rounds": int,        # total rounds in this session
    "guesses": [                 # list of previous guesses, newest last
        [
            {"letter": str, "status": "correct" | "present" | "absent"},
            ...
        ],
        ...
    ],
    "remaining_attempts": int,  # attempts left (starts at 6)
    "won": bool,                # whether the current round has been won
    "lost": bool,               # whether the current round has been lost
    "over": bool,               # whether the current round is over
    # "answer" is only present when "over" is True
    "answer": str | None,       # the answer word (only when over)
}
```

- `guesses` is a list of per-guess feedback. Each guess is a list of 5 objects
  with `letter` (str) and `status` (one of `"correct"`, `"present"`,
  `"absent"`).
- The `answer` key is **omitted** when the round is still in progress, and
  **present** only when `over` is `True`. Consumers should use `dict.get("answer")`
  or check `d["over"]` before accessing it.

### Return Value

A 5-letter alphabetic string. The `LlmPlayer` loop calls `.strip().lower()` on
the return value before validation. Invalid returns (wrong length, non-alpha,
not in the valid word list) are counted toward a per-round `MAX_INVALID` limit.

## `LlmPlayer` Class

### Constructor

```python
LlmPlayer(session: WordleSession, llm_callable: Callable[[dict], str])
```

- `session`: a configured `WordleSession` (controls round count, answer pool,
  log directory).
- `llm_callable`: the function invoked each turn with the current `GameState`
  dict.

### Main Loop (`run()`)

1. While `session.is_done` is `False`, call `session.start_round()`.
2. For each round:
   - Print round header (`f"--- Round {state.round}/{state.total_rounds} ---"`).
   - While `state.over` is `False`:
     - Call `llm_callable(state.to_dict())`.
     - Validate the guess (5 letters, alphabetic, in valid word list).
     - On invalid: increment counter, print warning; if `invalid_count >= MAX_INVALID`,
       skip the round.
     - On valid: call `session.submit_guess()`, print feedback.
   - Print win/loss result for the round.
3. Print final score and log path.

### Constants

- `MAX_INVALID = 10`: per-round limit for invalid LLM responses. Once reached,
  the current round is skipped and the loop advances to the next round.

### Feedback Format

Each valid guess is printed as:

```
  Guess: {word}
  Feedback: {LETTER}({status}) LETTER({status}) ...
```

where `status` is one of `"correct"`, `"present"`, `"absent"`.

## `GameState.to_dict()` Contract Details

The dictionary returned by `to_dict()` is the **sole interface** between the
game engine and the LLM callable. The schema is defined in
`wordle/api.py:GameState.to_dict()`.

Key behaviors:
- `guesses` uses the inner format `[{"letter": l, "status": s}, ...]` (not the
  `list[tuple[str, Status]]` used internally by `WordleGame`).
- `remaining_attempts` starts at 6 (from `wordle/game.py:MAX_ATTEMPTS`) and
  decrements with each valid guess.
- `answer` is conditionally included — it is set only when `game.is_over()` is
  `True`.

## Session Flow (`WordleSession`)

1. `WordleSession.__init__` loads the word list, selects the answer pool
   (first N words), and creates a CSV log file in `saved-log/` (or a custom
   `log_dir`).
2. `session.start_round()` creates a new `WordleGame` with the next answer word
   and returns a `GameState`.
3. `session.submit_guess(word)` validates and processes the guess, updates the
   `WordleGame`, logs results when the round ends, and returns
   `(feedback, new_state)`.
4. `session.is_done` returns `True` when all rounds have been played (or the
   `round_limit` is reached).

## Duplicate Letter Handling in `WordleGame.guess()`

The `guess()` method in `wordle/game.py` implements standard Wordle duplicate
letter logic:

1. **Correct pass**: Iterate through each position. If the guessed letter
   matches the answer at that position, mark it `"correct"` and set the
   answer's character at that position to `None` (consuming it).
2. **Present/absent pass**: For remaining non-correct positions, check if the
   guessed letter exists anywhere in the remaining answer characters. If it
   does, mark it `"present"` and consume that occurrence. Otherwise, mark it
   `"absent"`.

This ensures that duplicate guessed letters are not marked `"present"` more
times than they appear in the answer. The feedback is reflected in the
`guesses` array of `GameState.to_dict()`.

## External Callables Policy

The project uses Python stdlib for core functionality. Any LLM integration
(wrapping OpenAI, Anthropic, or other APIs) must be implemented in the
callable itself, not in the Wordle project code. Players accept callables
so users can provide their own HTTP client or API wrapper.

The `build_strategy_context()` function provides prompt context with two
sections: a mandatory `=== Game Rules ===` section and an optional
`=== Strategy Analysis ===` section (controlled by `include_analysis`).
External callables receive this context as a string parameter and can interpret
either or both sections.

## AgentPlayer — Multi-Agent Debate Player

`AgentPlayer` orchestrates three callables (negative, affirmative, judge)
per turn, replacing the single-callable `LlmPlayer` pattern with a structured
debate protocol.

### Constructor

```python
AgentPlayer(
    session: WordleSession,
    negative_fn: Callable[[dict, str, str, str], str],
    affirmative_fn: Callable[[dict, str, str, str, str], tuple[str, str]],
    judge_fn: Callable[[dict, str, list[dict]], tuple[str, str, str]],
    valid_words: set[str] | None = None,
    verbose: bool = False,
    max_debate_iterations: int = 3,
)
```

- `session`: a configured `WordleSession`.
- `negative_fn(state_dict, strategy_context, proposal_guess, proposal_reasoning) -> critique`: analyzes the Judge's proposed guess and reasoning, returns criticism.
- `affirmative_fn(state_dict, strategy_context, critique, proposal_guess, proposal_reasoning) -> (guess, argument)`: proposes a guess with supporting reasoning, considering both the Judge's proposal and the critique.
- `judge_fn(state_dict, strategy_context, transcript) -> (guess, reasoning, decision)`: reviews the debate transcript and returns a guess, reasoning, and a decision string (`"debate"` or `"guess"`).
- `valid_words`: optional set for validation; defaults to `wordle.words.valid_word_set()`.
- `verbose`: when `True`, prints the debate transcript each turn.
- `max_debate_iterations`: maximum number of Judge→Negative→Affirmative→Judge cycles (default 3). On the final iteration, the Judge is forced to guess.

### Debate Protocol (`_debate_turn`)

The debate is now an **iterative multi-round protocol**:

1. Build strategy context via `wordle.strategy.build_strategy_context()`.
2. **Judge initiates**: call `judge_fn(state_dict, strategy, [])` with an empty transcript. Returns `(judge_guess, judge_reasoning, judge_decision)`.
3. Append `{"role": "judge", "guess": ..., "reasoning": ...}` to the transcript.
4. **Loop** while `judge_decision == "debate"` and `iteration <= max_debate_iterations`:
   a. **Negative critiques**: call `negative_fn(state_dict, strategy, judge_guess, judge_reasoning)`. Append `{"role": "negative", "guess": ..., "content": critique}` to transcript.
   b. **Affirmative responds**: call `affirmative_fn(state_dict, strategy, critique, judge_guess, judge_reasoning)`. Returns `(affirm_guess, affirm_argument)`. Append `{"role": "affirmative", "guess": ..., "argument": ...}` to transcript.
   c. **Judge reviews**: call `judge_fn(state_dict, strategy, transcript)`. Returns `(judge_guess, judge_reasoning, judge_decision)`. Append `{"role": "judge", "guess": ..., "reasoning": ..., "decision": ...}` to transcript.
   d. On the **final iteration**, the Judge is forced to `decision="guess"` (no API call).
5. Return `(judge_guess, affirmative_guess)` — same return type as before for fallback compatibility.

### Validation & Fallback (in `run()`)

Same validation as `LlmPlayer`: length check, alphabetic check, valid word set check.
If the judge's guess is invalid:
- Retry once (call `_judge_fn` again), then fall back to affirmative's guess.
- If affirmative's guess also invalid, count toward `invalid_count` per normal logic.
- `MAX_INVALID = 10` (reused from `llm_player.py`).

### Key Files

| File | Role |
|---|---|
| `wordle/llm_player.py` | `LlmPlayer` class — the single-callable player |
| `wordle/agent_player.py` | `AgentPlayer` class — the multi-agent debate player |
| `wordle/strategy.py` | `build_strategy_context()` — game-state analysis for prompts (`GAME_RULES` + optional `=== Strategy Analysis ===` section) |
| `wordle/api.py` | `WordleSession`, `GameState` — session management and state serialization |
| `wordle/game.py` | `WordleGame` — core game logic and duplicate-letter feedback |
| `test_play.py` | `run_llm_example()`, `run_debate_example()`, `run_debate_example_newbie()`, and `run_deepseek_debate_example()` — reference usage |
| `wordle/llm_callables.py` | Factory functions for DeepSeek callables (`create_deepseek_negative`, `create_deepseek_affirmative`, `create_deepseek_judge`) |

### `build_strategy_context()` — Prompt Context Builder

```python
def build_strategy_context(
    state_dict: dict,
) -> str:
```

Returns a prompt context string with two sections:

| Section | Always present? | Content |
|---|---|---|
| `=== Game Rules ===` | **Yes** | Wordle rules, 5-letter secret word, 6 attempts, feedback types (correct/present/absent), valid word requirement, duplicate letter handling |
| `=== Strategy Analysis ===` | **Yes** | Eliminated letters, confirmed positions, present letters, candidate count, top letter frequencies |

- Called from `AgentPlayer._debate_turn()`, which accepts `strategy_kwargs` passed through as keyword arguments.

## Reference: `run_llm_example()`

```python
def run_llm_example() -> None:
    def dummy_llm(state: dict) -> str:
        return "crane"

    session = WordleSession()
    player = LlmPlayer(session, dummy_llm)
    player.run()
```

This function in `test_play.py` demonstrates the minimal integration:
create a session, create a player with a callable, and call `run()`.

## DeepSeek Callables

`wordle/llm_callables.py` provides factory functions that return callables
matching the `AgentPlayer` signatures, backed by the DeepSeek API (OpenAI-compatible).

### Factory Functions

```python
def create_deepseek_negative(
    api_key: str,
    model: str = "deepseek-chat",
) -> Callable[[dict, str, str, str], str]:
    ...

def create_deepseek_affirmative(
    api_key: str,
    model: str = "deepseek-chat",
) -> Callable[[dict, str, str, str, str], tuple[str, str]]:
    ...

def create_deepseek_judge(
    api_key: str,
    model: str = "deepseek-chat",
) -> Callable[[dict, str, list[dict]], tuple[str, str, str]]:
    ...
```

Each factory:
1. Creates an `openai.OpenAI(api_key=..., base_url="https://api.deepseek.com")` client.
2. Returns a closure that builds a prompt (strategy context + role-specific instructions),
   calls the API, and parses the response.

### Prompt Structure

All three callables use a two-message format:
- **System message**: role definition (critic, proposer, or judge) + game rules + instructions.
- **User message**: current game state + strategy context (from `build_strategy_context()`).

Role prompts:
- **Negative** (critic): "Analyze the Judge's proposed guess and the reasoning.
  Identify weaknesses, risks, or missed opportunities."
- **Affirmative** (proposer): "The Judge proposed a guess and the Critic has identified
  issues. Consider both perspectives and propose a guess with your reasoning."
- **Judge**: "Propose a guess and decide whether to finalize it or continue debating.
  Format: 'Decision: debate' or 'Decision: guess', then reasoning, then the 5-letter word."

### Output Parsing

DeepSeek may return markdown, extra text, or JSON. The callables use:
- `re.search(r'\b([a-z]{5})\b', response.lower())` to extract the first 5-letter word (fallback: `"crane"`).
- `re.search(r"Decision:\s*(debate|guess)", response, re.IGNORECASE)` to extract the Judge's decision (fallback: `"guess"`).

For the Judge, the full response text is used as the reasoning string.

### Error Handling

API calls are wrapped in `try/except openai.APIError`. On failure, the callable
returns a safe fallback guess (`"crane"`) so the game loop continues without crashing.

### Environment Setup

1. Create a `.env` file in the project root:
   ```
   DEEPSEEK_API_KEY=sk-your-key-here
   ```
2. Install optional dependencies:
   ```
   pip install wordle[openai,dotenv]
   ```
3. Run the demo:
   ```python
   from wordle.llm_callables import create_deepseek_negative, ...
   ```

### Usage Example

```python
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.environ["DEEPSEEK_API_KEY"]

from wordle.llm_callables import (
    create_deepseek_negative,
    create_deepseek_affirmative,
    create_deepseek_judge,
)
from wordle.agent_player import AgentPlayer
from wordle.api import WordleSession

session = WordleSession(answer_count=5)
player = AgentPlayer(
    session,
    create_deepseek_negative(api_key),
    create_deepseek_affirmative(api_key),
    create_deepseek_judge(api_key),
)
player.run()
```

### Dependencies

- `openai` — Python SDK for OpenAI-compatible APIs (used with DeepSeek base URL).
- `python-dotenv` — loads `.env` files for local development.

Both are optional extras (`wordle[openai,dotenv]`) — the core install remains
dependency-free. The `openai` and `dotenv` imports are lazy (inside factory
functions) so importing `llm_callables.py` does not require them to be installed.

## SingleLlmPlayer — Single-LLM Architecture

`SingleLlmPlayer` is a simpler alternative to `AgentPlayer` that uses a
**single LLM callable** (no multi-agent debate). It assembles a clean structured
prompt with modular sections and a readable game state format, then passes it
to the callable.

### New Files

| File | Purpose |
|---|---|
| `wordle/single_llm_player.py` | `SingleLlmPlayer` class |
| `wordle/prompt_builder.py` | `build_prompt()` — assembles 3-section prompt + rendered game state |
| `wordle/state_renderer.py` | `render_game_state()` — converts `GameState` to compact text format |

### Callable Contract

```python
Callable[[str], tuple[str, str]]
```

- **Input**: fully assembled prompt string (game rules + optional strategies + game state)
- **Output**: `(guess: str, reasoning: str)` — a single 5-letter word and the full LLM response text
- Same validation (length, alphabetic, valid word set) as `LlmPlayer`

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

The `render_game_state()` function converts `GameState.to_dict()` into a
compact, LLM-friendly text format:

```
Previous guesses:
1. [C, R, A, N, E] -> C:[absent] R:[present] A:[present] N:[absent] E:[absent]
2. [S, A, L, E, T] -> S:[absent] A:[correct] L:[absent] E:[absent] T:[present]

Remaining attempts: 4
```

Design choices:
- Letters formatted as `[C, R, A, N, E]` (space-separated inside brackets) to avoid tokenization issues.
- Feedback per letter in bracket format: `C:[absent]`
- Flat text the LLM can parse easily
- Only previous guesses with feedback, remaining attempts — nothing else

### `SingleLlmPlayer` Class

```python
SingleLlmPlayer(
    session: WordleSession,
    llm_callable: Callable[[str], tuple[str, str]],
    valid_words: set[str] | None = None,
    use_cot: bool = False,
    use_expert: bool = False,
    verbose: bool = False,
)
```

- `session`: a configured `WordleSession`.
- `llm_callable`: function invoked each turn with the assembled prompt string.
  Must return `(guess: str, reasoning: str)` — a 5-letter word and the full LLM
  response text.
- `valid_words`: optional set for validation; defaults to `wordle.words.valid_word_set()`.
- `use_cot`: when `True`, includes the chain-of-thought strategy section in the prompt.
- `use_expert`: when `True`, includes the expert-level strategy section in the prompt.
- `verbose`: when `True`, prints the prompt and reasoning before the guess line.

### Main Loop (`run()`)

1. While `session.is_done` is `False`, call `session.start_round()`.
2. For each round:
   - Build prompt via `build_prompt(state_dict, use_cot, use_expert)`.
   - If `verbose`, print the prompt.
   - Call `llm_callable(prompt)` → `(guess, reasoning)`.
   - If `verbose`, print the reasoning.
   - Validate the guess (5 letters, alphabetic, in valid word set).
   - On invalid: increment counter, print warning; if `invalid_count >= MAX_INVALID`,
     skip the round.
   - On valid: call `session.submit_guess()`, print feedback.
3. Print final score and log path.

### `build_prompt()` — Prompt Builder

```python
def build_prompt(
    state_dict: dict,
    use_cot: bool = False,
    use_expert: bool = False,
) -> str:
```

Assembles the full prompt string:
1. `GAME_RULES` — always included.
2. `CHAIN_OF_THOUGHT` — included when `use_cot=True`.
3. `EXPERT_STRATEGY` — included when `use_expert=True`.
4. Rendered game state — always included.

### `render_game_state()` — State Renderer

```python
def render_game_state(state_dict: dict) -> str:
```

Input: `GameState.to_dict()` with `guesses` as `list[list[dict]]` where each
inner dict has `{"letter": str, "status": "correct"|"present"|"absent"}`.

Output: compact text format as shown above.

Edge cases:
- **No previous guesses**: renders `"  No previous guesses."` instead of an empty list.

### `create_deepseek_single` Factory

```python
def create_deepseek_single(
    api_key: str,
    model: str = "deepseek-chat",
) -> Callable[[str], tuple[str, str]]:
```

A simple adapter in `wordle/llm_callables.py` that returns a `Callable[[str], tuple[str, str]]`
backed by the DeepSeek API. Returns `(_extract_guess(content), content)` where `content`
is the raw API response text (used as the reasoning string). On API error, falls back to
`("crane", "API error, fallback guess.")`.

### Usage Example

```python
from wordle.single_llm_player import SingleLlmPlayer
from wordle.api import WordleSession

def dummy_llm(prompt: str) -> tuple[str, str]:
    return "crane", "Always guess CRANE."

session = WordleSession()
player = SingleLlmPlayer(session, dummy_llm, verbose=True)
player.run()
```

With DeepSeek:

```python
from dotenv import load_dotenv
import os
load_dotenv()
api_key = os.environ["DEEPSEEK_API_KEY"]

from wordle.llm_callables import create_deepseek_single
from wordle.single_llm_player import SingleLlmPlayer
from wordle.api import WordleSession

session = WordleSession(answer_count=5)
player = SingleLlmPlayer(
    session,
    create_deepseek_single(api_key),
    use_cot=True,
    use_expert=True,
)
player.run()
```
