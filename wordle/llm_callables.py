from collections.abc import Callable
import re
import sys


def _extract_guess(text: str, fallback: str = "crane") -> str:
    matches = re.findall(r"\b([a-z]{5})\b", text.lower())
    return matches[-1] if matches else fallback


def _extract_decision(text: str, default: str = "guess") -> str:
    match = re.search(r"Decision:\s*(debate|guess)", text, re.IGNORECASE)
    return match.group(1).lower() if match else default


def create_deepseek_negative(
    api_key: str,
    model: str = "deepseek-v4-pro",
) -> Callable[[dict, str, str, str], str]:
    import openai

    client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    def negative_fn(
        state: dict, strategy: str, proposal_guess: str, proposal_reasoning: str
    ) -> str:
        system_prompt = (
            "You are a Wordle critic. The Judge has proposed a guess with "
            "supporting reasoning. Analyze the Judge's proposed guess and the "
            "reasoning. Identify weaknesses, risks, or missed opportunities. "
            "Be specific about eliminated letters and better alternatives."
        )
        user_message = (
            f"{strategy}\n\n"
            f"Judge's proposal guess: {proposal_guess}\n"
            f"Judge's reasoning: {proposal_reasoning}"
        )
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=1024,
                stream=False,
            )
            content = response.choices[0].message.content or ""
            reasoning_content = getattr(response.choices[0].message, "reasoning_content", None)
            if not content and reasoning_content:
                content = reasoning_content
            return content
        except openai.APIError as e:
            print(f"[DeepSeek API Error: {e}]", file=sys.stderr)
            return "Unable to analyze. Fallback to standard strategy."

    return negative_fn


def create_deepseek_affirmative(
    api_key: str,
    model: str = "deepseek-v4-pro",
) -> Callable[[dict, str, str, str, str], tuple[str, str]]:
    import openai

    client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    def affirmative_fn(
        state: dict,
        strategy: str,
        critique: str,
        proposal_guess: str,
        proposal_reasoning: str,
    ) -> tuple[str, str]:
        system_prompt = (
            "You are a Wordle proposer. The Judge proposed a guess and the "
            "Critic has identified issues. Consider both perspectives and "
            "propose a guess with your reasoning. "
            "End your response with the 5-letter word you propose."
        )
        user_message = (
            f"{strategy}\n\n"
            f"Judge's proposal guess: {proposal_guess}\n"
            f"Judge's reasoning: {proposal_reasoning}\n\n"
            f"Critique:\n{critique}"
        )
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=1024,
                stream=False,
            )
            content = response.choices[0].message.content or ""
            reasoning_content = getattr(response.choices[0].message, "reasoning_content", None)
            if not content and reasoning_content:
                content = reasoning_content
            guess = _extract_guess(content)
            return guess, content
        except openai.APIError as e:
            print(f"[DeepSeek API Error: {e}]", file=sys.stderr)
            return "crane", "Fallback to default guess."

    return affirmative_fn


def create_deepseek_judge(
    api_key: str,
    model: str = "deepseek-v4-pro",
) -> Callable[[dict, str, list[dict]], tuple[str, str, str]]:
    import openai

    client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    def judge_fn(
        state: dict, strategy: str, transcript: list[dict]
    ) -> tuple[str, str, str]:
        system_prompt = (
            "You are a Wordle judge. Your role is to propose a guess and "
            "decide whether to finalize it or continue debating.\n\n"
            "When the debate transcript is empty (first call), you must "
            "ALWAYS respond with 'Decision: debate' to allow the critics "
            "and proposers to weigh in. Only respond with 'Decision: guess' "
            "on subsequent calls, after reviewing the full debate.\n\n"
            "Format your response as follows:\n"
            "Decision: debate  (or Decision: guess)\n"
            "Then provide your reasoning.\n"
            "End with the 5-letter word you propose."
        )
        transcript_text = (
            "(No prior debate history — this is the initial proposal.)"
            if not transcript
            else _format_transcript(transcript)
        )
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": (
                            f"{strategy}\n\nDebate transcript so far:\n"
                            f"{transcript_text}"
                        ),
                    },
                ],
                temperature=0.3,
                max_tokens=400,
                stream=False,
            )
            content = response.choices[0].message.content or ""
            reasoning_content = getattr(response.choices[0].message, "reasoning_content", None)
            if not content and reasoning_content:
                content = reasoning_content
            guess = _extract_guess(content)
            decision = _extract_decision(content)
            return guess, content, decision
        except openai.APIError as e:
            print(f"[DeepSeek API Error: {e}]", file=sys.stderr)
            return "crane", "API error, fallback guess.", "guess"

    return judge_fn


def create_deepseek_single(
    api_key: str,
    model: str = "deepseek-chat",
) -> Callable[[str], tuple[str, str]]:
    import openai

    client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

    def single_fn(prompt: str) -> tuple[str, str]:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1000,
            )
            content = response.choices[0].message.content or ""
            reasoning_content = getattr(response.choices[0].message, "reasoning_content", None)
            if not content and reasoning_content:
                content = reasoning_content
            return _extract_guess(content), content
        except openai.APIError as e:
            print(f"[DeepSeek API Error: {e}]", file=sys.stderr)
            return _extract_guess("") or "crane", "API error, fallback guess."

    return single_fn


def _format_transcript(transcript: list[dict]) -> str:
    lines: list[str] = []
    for entry in transcript:
        role = entry.get("role", "unknown")
        if role == "negative":
            lines.append(f"Critic: {entry.get('content', '')}")
        elif role == "affirmative":
            lines.append(
                f"Proposer (guess={entry.get('guess', '')}): "
                f"{entry.get('argument', '')}"
            )
        elif role == "judge":
            guess = entry.get("guess", "")
            reasoning = entry.get("reasoning", "")
            decision = entry.get("decision", "")
            parts = [f"Judge (guess={guess}): {reasoning}"]
            if decision:
                parts.append(f"[Decision: {decision}]")
            lines.append(" ".join(parts))
        else:
            lines.append(f"{role}: {entry.get('content', '')}")
    return "\n".join(lines)
