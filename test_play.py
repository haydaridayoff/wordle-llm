from wordle.api import WordleSession
from wordle.llm_player import LlmPlayer


def _symbol(status: str) -> str:
    return {"correct": "[OK]", "present": "~", "absent": "[X]"}[status]


def main() -> None:
    session = WordleSession()

    while not session.is_done:
        state = session.start_round()
        print(f"\n--- Word {state.round}/{state.total_rounds} ---")

        while not state.over:
            print(f"Attempts left: {state.remaining_attempts}")
            guess = input("Guess (5 letters): ").strip().lower()

            if len(guess) != 5 or not guess.isalpha():
                print("  Invalid. Must be 5 letters.")
                continue

            feedback, state = session.submit_guess(guess)
            parts = [f"{g.upper()}{_symbol(s)}" for g, s in feedback]
            print("  " + " ".join(parts))

        if state.won:
            print(f"  Won in {len(state.guesses)}!")
        else:
            print(f"  Lost. Answer was revealed next round.")

    print(f"\nScore: {session.score}/{session._total}")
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

    print(f"\nScore: {session.score}/{session._total}")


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

    print(f"\nScore: {session.score}/{session._total}")
    print(f"Log saved to {session.log_path}")


if __name__ == "__main__":
    test_state_dump()
