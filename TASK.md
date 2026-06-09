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
