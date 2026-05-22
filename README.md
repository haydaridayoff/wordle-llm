# Wordle (CLI)

A command-line Wordle clone written in Python.

## Usage

```bash
pip install -e .
wordle
```

## Rules

- Guess the hidden 5-letter word in 6 attempts
- ✓ = correct letter in correct position
- ~ = correct letter in wrong position
- ✗ = letter not in the word

## Development

```bash
pip install -e ".[dev]"
pytest
```
