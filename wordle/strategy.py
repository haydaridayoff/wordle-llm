GAME_RULES = """=== Game Rules ===
You are playing Wordle. The rules:
- A secret 5-letter word has been chosen. You must guess it in 6 attempts.
- After each guess, each letter receives feedback:
    - "correct" (green): the letter is in the correct position.
    - "present" (yellow): the letter is in the word but in a different position.
    - "absent" (gray): the letter is not in the word.
- Each guess must be a valid 5-letter word.
- If a letter appears multiple times in a guess, it may be marked "absent" for
  some occurrences if the answer contains fewer copies of that letter. This is
  standard Wordle duplicate-letter handling.
"""


def _get_eliminated_letters(state_dict: dict) -> set[str]:
    eliminated: set[str] = set()
    for guess in state_dict["guesses"]:
        for item in guess:
            if item["status"] == "absent":
                eliminated.add(item["letter"])
    return eliminated


def _get_confirmed_positions(state_dict: dict) -> dict[int, str]:
    confirmed: dict[int, str] = {}
    for guess in state_dict["guesses"]:
        for i, item in enumerate(guess):
            if item["status"] == "correct":
                confirmed[i] = item["letter"]
    return confirmed


def _get_present_letters(state_dict: dict) -> set[str]:
    present: set[str] = set()
    for guess in state_dict["guesses"]:
        for item in guess:
            if item["status"] == "present":
                present.add(item["letter"])
    return present

def build_strategy_context(state_dict: dict) -> str:
    parts: list[str] = [GAME_RULES]

    eliminated = _get_eliminated_letters(state_dict)
    confirmed = _get_confirmed_positions(state_dict)
    present = _get_present_letters(state_dict)

    lines: list[str] = []
    lines.append("=== Strategy Analysis ===")

    if eliminated:
        letters = ", ".join(sorted(eliminated))
        lines.append(f"Eliminated letters: {letters}")
    else:
        lines.append("Eliminated letters: none")

    if confirmed:
        pos_str = "; ".join(
            f"position {p + 1}: {ch.upper()}" for p, ch in sorted(confirmed.items())
        )
        lines.append(f"Confirmed positions: {pos_str}")
    else:
        lines.append("Confirmed positions: none")

    if present:
        letters = ", ".join(sorted(present))
        lines.append(f"Present letters (position unknown): {letters}")
    else:
        lines.append("Present letters (position unknown): none")

    parts.append("\n".join(lines))

    return "\n\n".join(parts)
