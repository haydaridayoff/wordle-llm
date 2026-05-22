# Task: Build Wordle Python CLI Game

## Goal
Build a playable CLI Wordle clone in Python with symbol/text feedback (✓ ~ ✗), a bundled word list file, and unit tests.

## Implementation Steps

### 1. Project structure
```
wordle-python/
├── wordle/
│   ├── __init__.py
│   ├── game.py          # Core game logic
│   ├── words.py         # Word list loader
│   └── cli.py           # CLI interface
├── data/
│   └── words.txt        # ~2000 common 5-letter words
├── tests/
│   ├── __init__.py
│   └── test_game.py     # Unit tests
├── REQUIREMENTS.md       # Update with project info
├── TASK.md               # This file
├── pyproject.toml        # Project config
└── README.md             # Usage instructions
```

### 2. Create word list (`data/words.txt`)
- ~2000 common 5-letter English words, one per line
- First ~200 words = answer pool, rest = additional valid guesses
- No proper nouns, no obscure words

### 3. Implement word loader (`wordle/words.py`)
- `load_words(path)` → reads all words, validates 5-letter alphabetic
- `load_answer_pool(path, count=200)` → first N words
- Returns lists, also provides a `set` of all valid words for fast lookup

### 4. Implement game logic (`wordle/game.py`)
- `WordleGame` class
  - `__init__(answer: str, valid_words: set[str])`
  - `guess(word: str) -> list[tuple[str, str]]`
  - Returns list of `(letter, status)` where status ∈ `{"correct", "present", "absent"}`
  - Duplicate letter handling: match correct positions first, then present, remaining absent
  - `is_won()`, `is_lost()`, `remaining_attempts` (max 6)

### 5. Implement CLI (`wordle/cli.py`)
- `main()` entry point
- Select random answer from answer pool
- Loop up to 6 guesses:
  - Display past guesses with feedback
  - Prompt for input, validate (5 letters, in word list)
  - Show feedback
- Win/lose messages, reveal answer on loss
- Optional replay prompt

### 6. Write tests (`tests/test_game.py`)
- Test all guess scenarios including duplicates
- Test win/loss transitions
- Test invalid word rejection

### 7. Configure (`pyproject.toml`)
- Project name, Python >= 3.10
- pytest config
