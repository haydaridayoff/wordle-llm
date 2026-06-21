from collections.abc import Callable

from wordle.api import LooseWordleSession, WordleSession
from wordle.llm_player import LlmPlayer
from wordle.state_renderer import render_game_state


def run_specific_words(
    words: list[str],
    player_factory: Callable[[WordleSession], object],
    loose: bool = False,
) -> None:
    session_cls = LooseWordleSession if loose else WordleSession
    for i, word in enumerate(words):
        session = session_cls(answer_count=1, words=[word])
        player = player_factory(session)
        print(f"\n--- Word {i + 1}/{len(words)}: {word.upper()} ---")
        player.run()


def _symbol(status: str) -> str:
    return {"correct": "[OK]", "present": "~", "absent": "[X]"}[status]


def run_many_words(
    player_factory: Callable[[WordleSession], object],
    word_count: int = 200,
) -> None:
    for i in range(word_count):
        session = WordleSession(answer_count=1)
        player = player_factory(session)
        print(f"\n--- Word {i + 1}/{word_count} ---")
        player.run()


def run_interactive() -> None:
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


def run_debate_example() -> None:
    from wordle.agent_player import AgentPlayer

    def dummy_negative(
        state: dict, strategy: str, proposal_guess: str, proposal_reasoning: str
    ) -> str:
        return f"Analysis of game state: {len(state['guesses'])} guesses made. Judge proposed {proposal_guess}."

    def dummy_affirmative(
        state: dict, strategy: str, critique: str, proposal_guess: str, proposal_reasoning: str
    ) -> tuple[str, str]:
        return "crane", "Based on frequency analysis, CRANE is optimal."

    def dummy_judge(
        state: dict, strategy: str, transcript: list[dict]
    ) -> tuple[str, str, str]:
        if len(transcript) == 0:
            return "crane", "CRANE is a solid starting word.", "debate"
        return "salet", "SALET covers more common letters.", "guess"

    session = WordleSession()
    player = AgentPlayer(session, dummy_negative, dummy_affirmative, dummy_judge, verbose=True)
    player.run()


def run_debate_example_newbie() -> None:
    from wordle.agent_player import AgentPlayer
    from wordle.words import load_words

    def dummy_negative(
        state: dict, strategy: str, proposal_guess: str, proposal_reasoning: str
    ) -> str:
        return f"No strategy hints available. Guesses so far: {len(state['guesses'])}. Judge proposed {proposal_guess}."

    def dummy_affirmative(
        state: dict, strategy: str, critique: str, proposal_guess: str, proposal_reasoning: str
    ) -> tuple[str, str]:
        return "crane", "CRANE is a common starting word."

    def dummy_judge(
        state: dict, strategy: str, transcript: list[dict]
    ) -> tuple[str, str, str]:
        if len(transcript) == 0:
            return "crane", "CRANE is a safe choice.", "debate"
        return "salet", "SALET is a better alternative.", "guess"

    session = WordleSession(answer_count=3)
    words = set(load_words())
    player = AgentPlayer(
        session,
        dummy_negative,
        dummy_affirmative,
        dummy_judge,
        valid_words=words,
    )
    player.run()


def run_deepseek_debate_example() -> None:
    import os
    from dotenv import load_dotenv

    load_dotenv(override=True)
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")

    from wordle.llm_callables import (
        create_deepseek_negative,
        create_deepseek_affirmative,
        create_deepseek_judge,
    )
    from wordle.agent_player import AgentPlayer
    from wordle.api import WordleSession

    session = WordleSession(answer_count=5)
    player = AgentPlayer(
        session,
        create_deepseek_negative(api_key),
        create_deepseek_affirmative(api_key),
        create_deepseek_judge(api_key),
        verbose=True,
    )
    player.run()


def run_single_llm_example() -> None:
    from wordle.single_llm_player import SingleLlmPlayer

    def dummy_llm(prompt: str) -> tuple[str, str]:
        return "crane", "Always guess CRANE."

    session = WordleSession(answer_count=1)
    player = SingleLlmPlayer(session, dummy_llm, verbose=True)
    player.run()


def test_state_renderer() -> None:
    session = WordleSession(answer_count=1)
    state = session.start_round()

    print("=== Turn 1: Empty state ===")
    print(render_game_state(state.to_dict()))

    session.submit_guess("crane")
    state = session.get_state()

    print("\n=== Turn 2: After CRANE ===")
    print(render_game_state(state.to_dict()))

    session.submit_guess("slate")
    state = session.get_state()

    print("\n=== Turn 3: After SLATE ===")
    print(render_game_state(state.to_dict()))


def run_single_deepseek_example() -> None:
    import os
    from dotenv import load_dotenv

    load_dotenv(override=True)
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")

    from wordle.llm_callables import create_deepseek_single
    from wordle.single_llm_player import SingleLlmPlayer

    session = WordleSession(answer_count=5)
    player = SingleLlmPlayer(
        session,
        create_deepseek_single(api_key),
        use_cot=True,
        use_expert=True,
        verbose=True,
    )
    player.run()


if __name__ == "__main__":
    run_interactive()
