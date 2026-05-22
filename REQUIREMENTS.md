# Wordle CLI - Requirements

## Overview
A CLI Wordle clone with symbol/text feedback, a bundled word list, and unit tests.

## Requirements
- Python >= 3.10
- No external dependencies (stdlib only)
- Feedback: correct = checkmark, present = tilde, absent = X symbol
- Word source: data/words.txt
- First 5 words = answer pool, rest = valid guesses
- 6 attempts max
- Replay prompt on game over

## Interface
- CLI / Terminal
- No web framework
- Input prompt for guesses
- Display past guesses with symbol feedback

## Word List
- data/words.txt
- 10 common 5-letter words (prototype)
- First 5 words form the answer pool
- All words are valid guesses
- One word per line, lowercase
