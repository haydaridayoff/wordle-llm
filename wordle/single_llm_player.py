from collections.abc import Callable

from wordle.api import WordleSession
from wordle.llm_player import MAX_INVALID
from wordle.prompt_builder import build_prompt


class SingleLlmPlayer:
    def __init__(
        self,
        session: WordleSession,
        llm_callable: Callable[[str], tuple[str, str]],
        valid_words: set[str] | None = None,
        use_cot: bool = False,
        use_expert: bool = False,
        verbose: bool = False,
    ) -> None:
        self._session = session
        self._llm = llm_callable
        self._valid_words = valid_words
        self._use_cot = use_cot
        self._use_expert = use_expert
        self._verbose = verbose

    def run(self) -> int:
        while not self._session.is_done:
            state = self._session.start_round()
            if state is None:
                break

            invalid_count = 0

            while not state.over:
                prompt = build_prompt(
                    state.to_dict(),
                    use_cot=self._use_cot,
                    use_expert=self._use_expert,
                )

                if self._verbose:
                    print(f"  Prompt:\n{prompt}\n  End Prompt")

                guess, reasoning = self._llm(prompt)
                guess = guess.strip().lower()

                if self._verbose:
                    print(f"  Reasoning:\n{reasoning}\n  End Reasoning")

                if len(guess) != 5 or not guess.isalpha():
                    print(f"\033[91m  [INVALID] Guess not 5 letters: {guess}\033[0m")
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        break
                    continue

                if self._valid_words is not None and guess not in self._valid_words:
                    print(f"\033[91m  [INVALID] '{guess}' not in word list\033[0m")
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        break
                    continue

                try:
                    feedback, state = self._session.submit_guess(guess)
                except ValueError:
                    print(f"\033[91m  [INVALID] ValueError from submit_guess: {guess}\033[0m")
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        break
                    continue

                parts = [f"{g.upper()}({s})" for g, s in feedback]
                print(f"  Guess: {guess}")
                print(f"  Feedback: {' '.join(parts)}")

            if state.won:
                print(f"  Won in {len(state.guesses)} guesses!")
            else:
                print(f"  Lost. Answer was: {state.answer}")

        score = self._session.score
        print(f"Final score: {score}/{self._session.total_rounds}")
        print(f"Log saved to {self._session.log_path}")
        return score
