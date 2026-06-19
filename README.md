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

## LLM Demo (DeepSeek)

Run the debate player against the DeepSeek API:

```powershell
# Copy the template and add your API key
copy .env.example .env
# Edit .env: DEEPSEEK_API_KEY=sk-your-real-key-here

# Install optional dependencies
pip install -e ".[openai,dotenv]"

# Run the demo (with verbose debate output)
python -c "from test_play import run_deepseek_debate_example; run_deepseek_debate_example()"
```

The verbose mode prints the critic's analysis, proposer's argument, and judge's final guess for each turn. API errors are printed to stderr with a `[DeepSeek API Error: ...]` message instead of failing silently.

### Running unit tests

```bash
pip install -e ".[dev]"
pytest
```
