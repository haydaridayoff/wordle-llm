STATUS_SYMBOLS = {
    "correct": "[correct]",
    "present": "[present]",
    "absent": "[absent]",
}


def render_game_state(state_dict: dict) -> str:
    guesses = state_dict.get("guesses", [])
    remaining = state_dict.get("remaining_attempts", 0)

    lines: list[str] = ["Previous guesses:"]

    if not guesses:
        lines.append("  No previous guesses.")
    else:
        for i, guess in enumerate(guesses, start=1):
            letters = ", ".join(item["letter"].upper() for item in guess)
            feedback = " ".join(
                f"{item['letter'].upper()}:{STATUS_SYMBOLS[item['status']]}"
                for item in guess
            )
            lines.append(f"{i}. [{letters}] -> {feedback}")

    lines.append(f"\nRemaining attempts: {remaining}")
    return "\n".join(lines)
