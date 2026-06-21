import sys; sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import json, os
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(override=True)
api_key = os.environ["DEEPSEEK_API_KEY"]

from wordle.api import LooseWordleSession
from wordle.single_llm_player import SingleLlmPlayer
from wordle.llm_callables import create_deepseek_single

BENCHMARK_WORDS = json.loads(Path("data/benchmark-words.json").read_text(encoding="utf-8"))

results = []

for word in BENCHMARK_WORDS:
    print(f"\n{'=' * 60}")
    print(f"WORD: {word.upper()}")
    print(f"{'=' * 60}")

    session = LooseWordleSession(answer_count=1, words=[word])
    player = SingleLlmPlayer(
        session,
        create_deepseek_single(api_key),
        use_cot=True,
        use_expert=True,
        verbose=True,
        valid_words=None,
    )
    player.run()

    won = session._game.is_won() if session._game else False
    guesses = len(session._game.guesses()) if session._game else 0
    results.append({"word": word, "won": won, "guesses": guesses})

print(f"\n{'=' * 60}")
print("BENCHMARK SUMMARY")
print("=" * 60)
wins = sum(1 for r in results if r["won"])
print(f"Overall: {wins}/{len(results)} wins")
print()
for r in results:
    status = "\033[92mWIN\033[0m" if r["won"] else "\033[91mLOSE\033[0m"
    print(f"  {r['word'].upper():8s} {status}  ({r['guesses']} guesses)")
