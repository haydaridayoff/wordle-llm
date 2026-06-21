from collections.abc import Callable

from wordle.api import WordleSession

MAX_INVALID = 10


class LlmPlayer:
    def __init__(self, session: WordleSession, llm_callable: Callable[[dict], str]) -> None:
        self._session = session
        self._llm = llm_callable

    def run(self) -> int:
        while not self._session.is_done:
            state = self._session.start_round()
            if state is None:
                break

            invalid_count = 0

            while not state.over:
                guess = self._llm(state.to_dict())
                guess = guess.strip().lower()

                if len(guess) != 5 or not guess.isalpha():
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        break
                    continue

                try:
                    feedback, state = self._session.submit_guess(guess)
                except ValueError:
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        break
                    continue

            if state.won:
                print(f"  Won in {len(state.guesses)} guesses!")
            else:
                print(f"  Lost. Answer was: {state.answer}")

        score = self._session.score
        print(f"Final score: {score}/{self._session.total_rounds}")
        print(f"Log saved to {self._session.log_path}")
        return score
