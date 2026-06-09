from wordle.api import WordleSession
from wordle.llm_player import LlmPlayer


def _symbol(status: str) -> str:
    return {"correct": "[OK]", "present": "~", "absent": "[X]"}[status]


def main() -> None:
    session = WordleSession()

    while not session.is_done:
        state = session.start_round()
        if state is None:
            break

        print(f"\n--- Word {state.round}/{state.total_rounds} ---")

        while not state.over:
            print(f"Attempts left: {state.remaining_attempts}")
            try:
                guess = input("Guess (5 letters): ").strip().lower()
            except EOFError:
                print("\nInput closed. Exiting.")
                return

            if len(guess) != 5 or not guess.isalpha():
                print("  Invalid. Must be 5 letters.")
                continue

            try:
                feedback, state = session.submit_guess(guess)
            except ValueError as e:
                print(f"  {e}")
                continue

            parts = [f"{g.upper()}{_symbol(s)}" for g, s in feedback]
            print("  " + " ".join(parts))

        if state.won:
            print(f"  Won in {len(state.guesses)}!")
        else:
            print(f"  Lost. The word was: {state.answer}")

    print(f"\nScore: {session.score}/{session.total_rounds}")
    print(f"Log saved to {session.log_path}")


def test_state_dump() -> None:
    from pprint import pprint

    session = WordleSession()
    state = session.start_round()
    print("\n=== Initial State ===")
    pprint(state.to_dict())

    print("\n=== After guess 'hello' ===")
    feedback, state = session.submit_guess("hello")
    pprint(state.to_dict())

    print("\n=== After guess 'crane' (win) ===")
    feedback, state = session.submit_guess("crane")
    pprint(state.to_dict())

    print(f"\nScore: {session.score}/{session.total_rounds}")


def run_llm_example() -> None:
    def dummy_llm(state: dict) -> str:
        return "crane"

    session = WordleSession()
    player = LlmPlayer(session, dummy_llm)
    player.run()


def test_all_rounds() -> None:
    session = WordleSession()

    while not session.is_done:
        state = session.start_round()
        print(f"\n--- Round {state.round}/{state.total_rounds} ---")

        while not state.over:
            feedback, state = session.submit_guess("crane")
            parts = [f"{g.upper()}{_symbol(s)}" for g, s in feedback]
            print("  " + " ".join(parts))

        if state.won:
            print(f"  Won in {len(state.guesses)}!")
        else:
            print(f"  Lost.")

    print(f"\nScore: {session.score}/{session.total_rounds}")
    print(f"Log saved to {session.log_path}")


if __name__ == "__main__":
    test_state_dump()
