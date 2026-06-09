import pathlib
from typing import Final

from wordle.api import WordleSession, MAX_ATTEMPTS

STATUS_SYMBOLS: Final[dict[str, str]] = {
    "correct": "\u2713",
    "present": "~",
    "absent": "\u2717",
}


def _format_feedback(
    guess_result: list[tuple[str, str]],
) -> str:
    parts: list[str] = []
    for letter, status in guess_result:
        symbol = STATUS_SYMBOLS[status]
        parts.append(f"{letter.upper()}{symbol}")
    return " ".join(parts)


def main() -> None:
    session = WordleSession()

    while not session.is_done:
        state = session.start_round()
        if state is None:
            break

        print(f"\n--- Round {state.round}/{state.total_rounds} ---")
        print(f"Guess the 5-letter word! ({MAX_ATTEMPTS} attempts)\n")

        while not state.over:
            print(f"Attempt {len(state.guesses) + 1}/{MAX_ATTEMPTS}")

            try:
                guess = input("Enter your guess: ").strip().lower()
            except EOFError:
                print("\nInput closed. Exiting.")
                return

            if len(guess) != 5 or not guess.isalpha():
                print("Guess must be exactly 5 letters.\n")
                continue

            try:
                feedback, state = session.submit_guess(guess)
            except ValueError as e:
                print(f"{e}\n")
                continue

            print(_format_feedback(feedback))
            print()

        if state.won:
            print(
                f"You won in {len(state.guesses)} guess"
                f"{'es' if len(state.guesses) > 1 else ''}!"
            )
        else:
            print(f"You lost! The word was: {state.answer}")

    print(f"\n=== Game Over ===")
    print(f"Final score: {session.score}/{session.total_rounds}")
    print(f"Log saved to {session.log_path}")


if __name__ == "__main__":
    main()
