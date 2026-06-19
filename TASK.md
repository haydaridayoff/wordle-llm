# Task: Build Wordle Python CLI Game

## Goal
Build a playable CLI Wordle clone in Python with symbol/text feedback (✓ ~ ✗), a bundled word list file, and unit tests.

## Status: Complete

All tasks implemented and 42 tests passing.

## Project Structure
```
wordle-python/
├── wordle/
│   ├── __init__.py
│   ├── game.py          # Core game logic (+ valid_words validation)
│   ├── words.py         # Word list loader
│   ├── api.py           # Session/round management, CSV logging
│   ├── cli.py           # CLI interface
│   └── llm_player.py    # Programmatic LLM player
├── data/
│   └── words.txt        # ~2000 common 5-letter words
├── tests/
│   ├── __init__.py
│   ├── test_game.py     # Unit tests (game logic, duplicates, validation)
│   └── test_api.py      # Unit tests (session, rounds, CSV logging)
├── REQUIREMENTS.md
├── TASK.md
├── pyproject.toml
├── README.md
└── test_play.py         # Manual play scripts
```

## Known Limitations
- Words are played in fixed order (from answer pool), not randomly selected
- No replay prompt (hardcoded to play all rounds)
- Word list is ASCII-only 5-letter words from a public dictionary

## Task: LLM Player Architecture

**Status**: Complete

**Objective**: Document the existing LLM player architecture so that future
developers can understand the `LlmPlayer` class, the `llm_callable` contract,
and the `GameState.to_dict()` interface without reading every source file.

**Deliverable**: `docs/llm_architecture.md`

**Details**:
- Documents `LlmPlayer` constructor, `run()` loop, and `MAX_INVALID` constant.
- Documents the `llm_callable` contract: `Callable[[dict], str]`.
- Documents the `GameState.to_dict()` output schema (dict keys, conditional
  `answer` field, guess feedback format).
- Documents `WordleSession` flow: `start_round()`, `submit_guess()`, `is_done`.
- Documents duplicate letter handling in `WordleGame.guess()`.
- Notes the stdlib-only constraint and that LLM API wrappers belong outside
  the project.
- References `run_llm_example()` in `test_play.py` as a usage example.

## Task: DeepSeek LLM Callables

**Status**: Complete

**Objective**: Provide factory functions for DeepSeek API-backed callables that
match the `AgentPlayer` signatures, with `.env`-based API key configuration.

**Deliverables**:
- `wordle/llm_callables.py` — factory functions (`create_deepseek_negative`,
  `create_deepseek_affirmative`, `create_deepseek_judge`).
- `pyproject.toml` — `openai` and `dotenv` optional dependencies.
- `.env.example` — template for the `DEEPSEEK_API_KEY` environment variable.
- `.gitignore` — ignores `.env` files.
- `test_play.py` — `run_deepseek_debate_example()` demo function.
- Updated `docs/llm_architecture.md` — documents DeepSeek callables.

**Details**:
- Uses `openai` Python package with `base_url="https://api.deepseek.com"`.
- Lazy imports (`openai`, `dotenv`) to keep core install dependency-free.
- Each factory creates a client, returns a closure that calls the API and parses the response.
- Output parsing: regex `\b([a-z]{5})\b` to extract 5-letter guesses.
- Error handling: `try/except openai.APIError` with fallback to `"crane"`.
- Prompt structure: system message (role + instructions) + user message (strategy context).

## Task: Multi-Agent Debate Player

**Status**: Complete

**Objective**: Implement a multi-agent debate player (`AgentPlayer`) that
orchestrates three callables (negative, affirmative, judge) per turn.

**Deliverables**:
- `wordle/strategy.py` — `build_strategy_context()` function for game-state analysis.
- `wordle/agent_player.py` — `AgentPlayer` class with debate protocol.
- `test_play.py` — `run_debate_example()` function demonstrating usage.
- Updated `docs/llm_architecture.md` — documents the debate player.

**Details**:
- `AgentPlayer` constructor accepts `negative_fn`, `affirmative_fn`, `judge_fn` callables.
- `_debate_turn()` runs the three-callable protocol and returns the judge's guess.
- Validation and fallback logic lives in `run()`, mirroring the `LlmPlayer` pattern.
- `build_strategy_context()` analyzes game state: eliminated letters, confirmed
  positions, present letters, and letter frequency among remaining candidates.
- No changes to `game.py`, `api.py`, `cli.py`, or `words.py`.
