# Word List Module

Path: `wordle/words.py`

## Overview

Loads 5-letter words from a bundled text file. The file lives at `data/words.txt` relative to the project root.

## Functions

### `load_words(path=None) -> list[str]`

Reads all words from the file. Each line is stripped and validated (exactly 5 alphabetic characters, lowercase). Lines that don't match are silently skipped.

### `load_answer_pool(path=None, count=5) -> list[str]`

Returns the first `count` words from the file. Used as the answer pool for a game session.

### `valid_word_set(path=None) -> set[str]`

Returns all words as a set for fast membership checks.

### `words_path() -> pathlib.Path`

Returns the resolved path to `data/words.txt`.

## File Format

- One word per line
- Lowercase preferred (case is normalized in code)
- Empty lines and non-5-alpha lines are ignored

## Path Resolution

The data directory is resolved relative to the module file location using `pathlib.Path(__file__).resolve()`, ensuring it works regardless of working directory.
