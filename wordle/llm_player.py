from collections.abc import Callable

from wordle.api import WordleSession


class LlmPlayer:
    def __init__(self, session: WordleSession, llm_callable: Callable[[dict], str]) -> None:
        self._session = session
        self._llm = llm_callable

    def run(self) -> int:
        while not self._session.is_done:
            state = self._session.start_round()
            if state is None:
                break

            print(f"--- Round {state.round}/{state.total_rounds} ---")
            print(f"Word: {state.to_dict()['round']}")

            while not state.over:
                guess = self._llm(state.to_dict())
                guess = guess.strip().lower()

                if len(guess) != 5 or not guess.isalpha():
                    print(f"  LLM returned invalid guess: {guess!r}")
                    continue

                feedback, state = self._session.submit_guess(guess)
                parts = [f"{g.upper()}({s})" for g, s in feedback]
                print(f"  Guess: {guess}")
                print(f"  Feedback: {' '.join(parts)}")

            if state.won:
                print(f"  Won in {len(state.guesses)} guesses!")
            else:
                print(f"  Lost. Answer was {state.to_dict()['round']}")

        score = self._session.score
        print(f"\n=== Game Over ===")
        print(f"Final score: {score}/{self._session._total}")
        print(f"Log saved to {self._session.log_path}")
        return score
