from wordle.state_renderer import render_game_state

GAME_RULES = """=== GAME RULES ===
You are playing Wordle. The rules:
- A secret 5-letter word has been chosen. You must guess it in 6 attempts.
- After each guess, each letter receives feedback:
    - "correct" (green): the letter is in the correct position.
    - "present" (yellow): the letter is in the word but in a different position.
    - "absent" (gray): the letter is not in the word.
- Each guess must be a valid 5-letter word.
- If a letter appears multiple times in a guess, it may be marked "absent" for
  some occurrences if the answer contains fewer copies of that letter.
"""

CHAIN_OF_THOUGHT = """=== ADDITIONAL STRATEGIES ===
Think step by step:
1. Review the feedback from each previous guess.
2. Identify which letters are eliminated, confirmed, or present but misplaced.
3. List possible words that fit the known constraints.
4. Choose the best next guess that maximizes information gain.
5. Output your final guess as a single 5-letter word.
"""

EXPERT_STRATEGY = """=== ADDITIONAL STRATEGIES+ ===
Expert-level guidance:
- Prioritize words with common vowels (A, E, I, O, U) and frequent consonants (S, T, R, N, L).
- Avoid reusing eliminated letters.
- Use feedback to narrow down positions — a "present" letter should be tried in different positions.
- When multiple candidates exist, prefer words with no duplicate letters to maximize information.
- Consider the remaining attempt count — be more aggressive early, more conservative late.
"""

STRATEGY_NONE = ""


def build_prompt(
    state_dict: dict,
    use_cot: bool = False,
    use_expert: bool = False,
) -> str:
    sections: list[str] = [GAME_RULES]

    if use_cot:
        sections.append(CHAIN_OF_THOUGHT)
    if use_expert:
        sections.append(EXPERT_STRATEGY)

    sections.append(render_game_state(state_dict))

    return "\n\n".join(sections)
