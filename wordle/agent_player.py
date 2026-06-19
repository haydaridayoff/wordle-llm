from collections.abc import Callable

from wordle.api import WordleSession, GameState
from wordle.llm_player import MAX_INVALID
from wordle.strategy import build_strategy_context
from wordle.words import valid_word_set


class AgentPlayer:
    def __init__(
        self,
        session: WordleSession,
        negative_fn: Callable[[dict, str, str, str], str],
        affirmative_fn: Callable[[dict, str, str, str, str], tuple[str, str]],
        judge_fn: Callable[[dict, str, list[dict]], tuple[str, str, str]],
        valid_words: set[str] | None = None,
        verbose: bool = False,
        max_debate_iterations: int = 3,
    ) -> None:
        self._session = session
        self._negative_fn = negative_fn
        self._affirmative_fn = affirmative_fn
        self._judge_fn = judge_fn
        self._valid_words = (
            valid_word_set() if valid_words is None else valid_words
        )
        self._verbose = verbose
        self._max_debate_iterations = max_debate_iterations

    def _debate_turn(
        self,
        state: GameState,
        strategy_kwargs: dict | None = None,
    ) -> tuple[str, str]:
        state_dict = state.to_dict()
        strategy = build_strategy_context(
            state_dict,
            **(strategy_kwargs or {}),
        )
        transcript: list[dict] = []

        judge_guess, judge_reasoning, judge_decision = self._judge_fn(
            state_dict, strategy, transcript
        )
        transcript.append(
            {"role": "judge", "guess": judge_guess, "reasoning": judge_reasoning}
        )

        affirm_guess = judge_guess
        iteration = 1

        while judge_decision == "debate" and iteration <= self._max_debate_iterations:
            critique = self._negative_fn(
                state_dict, strategy, judge_guess, judge_reasoning
            )
            transcript.append(
                {"role": "negative", "guess": judge_guess, "content": critique}
            )

            affirm_guess, affirm_argument = self._affirmative_fn(
                state_dict, strategy, critique, judge_guess, judge_reasoning
            )
            transcript.append(
                {
                    "role": "affirmative",
                    "guess": affirm_guess,
                    "argument": affirm_argument,
                }
            )

            if iteration == self._max_debate_iterations:
                judge_decision = "guess"
            else:
                judge_guess, judge_reasoning, judge_decision = self._judge_fn(
                    state_dict, strategy, transcript
                )
                transcript.append(
                    {
                        "role": "judge",
                        "guess": judge_guess,
                        "reasoning": judge_reasoning,
                        "decision": judge_decision,
                    }
                )

            iteration += 1

        if self._verbose:
            if iteration == 1:
                print("  --- Debate (no iterations needed) ---")
            else:
                print(f"  --- Debate (iteration {iteration - 1}/{self._max_debate_iterations}) ---")
            for entry in transcript:
                role = entry.get("role", "unknown")
                try:
                    if role == "judge":
                        g = entry.get("guess", "")
                        r = entry.get("reasoning", "")
                        d = entry.get("decision", "")
                        d_str = f" [{d}]" if d else ""
                        print(f"  Judge ({g}): {r}{d_str}")
                    elif role == "negative":
                        c = entry.get("content", "")
                        print(f"  Critic: {c}")
                    elif role == "affirmative":
                        g = entry.get("guess", "")
                        a = entry.get("argument", "")
                        print(f"  Proposer ({g}): {a}")
                except UnicodeEncodeError:
                    ascii_args = {}
                    for k, v in entry.items():
                        if isinstance(v, str):
                            ascii_args[k] = v.encode("ascii", "replace").decode("ascii")
                        else:
                            ascii_args[k] = v
                    role = ascii_args.get("role", "unknown")
                    if role == "judge":
                        print(f"  Judge ({ascii_args.get('guess', '')}): {ascii_args.get('reasoning', '')}")
                    elif role == "negative":
                        print(f"  Critic: {ascii_args.get('content', '')}")
                    elif role == "affirmative":
                        print(f"  Proposer ({ascii_args.get('guess', '')}): {ascii_args.get('argument', '')}")
            print("  --- End Debate ---")

        return judge_guess, affirm_guess

    def run(self) -> int:
        while not self._session.is_done:
            state = self._session.start_round()
            if state is None:
                break

            print(f"--- Round {state.round}/{state.total_rounds} ---")
            invalid_count = 0

            while not state.over:
                judge_guess, affirmative_guess = self._debate_turn(state)
                guess = judge_guess.strip().lower()

                valid = True

                if len(guess) != 5 or not guess.isalpha():
                    print(f"  LLM returned invalid guess: {guess!r}")
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        print("  Too many invalid guesses, skipping round.")
                        break
                    guess = affirmative_guess.strip().lower()
                    if len(guess) != 5 or not guess.isalpha():
                        print(f"  LLM returned invalid guess: {guess!r}")
                        invalid_count += 1
                        if invalid_count >= MAX_INVALID:
                            print(
                                "  Too many invalid guesses, skipping round."
                            )
                            break
                    valid = False

                if valid and guess not in self._valid_words:
                    print(f"  LLM returned invalid word: {guess!r}")
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        print("  Too many invalid guesses, skipping round.")
                        break
                    guess = affirmative_guess.strip().lower()
                    if guess not in self._valid_words:
                        print(f"  LLM returned invalid word: {guess!r}")
                        invalid_count += 1
                        if invalid_count >= MAX_INVALID:
                            print(
                                "  Too many invalid guesses, skipping round."
                            )
                            break
                    continue

                if not valid:
                    continue

                try:
                    feedback, state = self._session.submit_guess(guess)
                except ValueError:
                    print(f"  LLM returned invalid word: {guess!r}")
                    invalid_count += 1
                    if invalid_count >= MAX_INVALID:
                        print("  Too many invalid guesses, skipping round.")
                        break
                    continue

                parts = [
                    f"{g.upper()}({s})" for g, s in feedback
                ]
                print(f"  Guess: {guess}")
                print(f"  Feedback: {' '.join(parts)}")

            if state.won:
                print(f"  Won in {len(state.guesses)} guesses!")
            else:
                print(f"  Lost. Answer was: {state.answer}")

        score = self._session.score
        print(f"\n=== Game Over ===")
        print(f"Final score: {score}/{self._session.total_rounds}")
        print(f"Log saved to {self._session.log_path}")
        return score
