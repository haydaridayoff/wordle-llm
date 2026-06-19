"""
Test program to check DeepSeek model responses for the debate protocol.
Tests deepseek-v4-flash and deepseek-v4-pro with various prompts.
"""
import openai
import os
import re
import sys
from dotenv import load_dotenv

load_dotenv(override=True)
api_key = os.environ.get("DEEPSEEK_API_KEY", "")

flash_client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
pro_client = openai.OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def _extract_guess(text: str, fallback: str = "crane") -> str:
    match = re.search(r"\b([a-z]{5})\b", text.lower())
    return match.group(1) if match else fallback


def _extract_decision(text: str, default: str = "guess") -> str:
    match = re.search(r"Decision:\s*(debate|guess)", text, re.IGNORECASE)
    return match.group(1).lower() if match else default


def test_model(name: str, model: str, system_prompt: str, user_message: str, **kwargs):
    print(f"\n{'='*60}")
    print(f"Model: {model} ({name})")
    print(f"{'='*60}")
    try:
        client = flash_client if "flash" in model else pro_client
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            **kwargs,
        )
        content = response.choices[0].message.content or ""
        rc = getattr(response.choices[0].message, "reasoning_content", None)

        print(f"--- content ({len(content)} chars) ---")
        print(content if content else "(empty)")
        if rc:
            print(f"\n--- reasoning_content ({len(rc)} chars, first 400) ---")
            print(rc[:400])
        print(f"\n--- extracted ---")
        print(f"  guess:   {_extract_guess(content)}")
        print(f"  decision: {_extract_decision(content)}")
    except Exception as e:
        print(f"ERROR: {e}")
    print()


# Test 1: Simple judge prompt (empty transcript - initial proposal)
judge_system = (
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

strategy = (
    "=== Game Rules ===\n"
    "You are playing Wordle. The rules: A secret 5-letter word has been chosen. You must guess it in 6 attempts.\n"
    "=== Strategy Analysis ===\n"
    "No guesses have been made yet. No letters eliminated. Start with a strong opening word."
)

empty_transcript = "(No prior debate history — this is the initial proposal.)"

user_msg = f"{strategy}\n\nDebate transcript so far:\n{empty_transcript}"

# Test both models with standard params
print("=== TEST 1: Judge with empty transcript (no reasoning_effort) ===")
test_model("flash", "deepseek-v4-flash", judge_system, user_msg,
           temperature=0.3, max_tokens=400, stream=False)
test_model("pro", "deepseek-v4-pro", judge_system, user_msg,
           temperature=0.3, max_tokens=400, stream=False)

# Test with reasoning_effort="high"
print("=== TEST 2: Judge with empty transcript (reasoning_effort='high') ===")
test_model("flash", "deepseek-v4-flash", judge_system, user_msg,
           temperature=0.3, max_tokens=400, stream=False, reasoning_effort="high")
test_model("pro", "deepseek-v4-pro", judge_system, user_msg,
           temperature=0.3, max_tokens=400, stream=False, reasoning_effort="high")


# Test 2: Simple negative prompt
negative_system = (
    "You are a Wordle critic. The Judge has proposed a guess with "
    "supporting reasoning. Analyze the Judge's proposed guess and the "
    "reasoning. Identify weaknesses, risks, or missed opportunities."
)

negative_msg = (
    f"{strategy}\n\n"
    f"Judge's proposal guess: crane\n"
    f"Judge's reasoning: CRANE tests common letters C, R, A, N, E."
)

print("=== TEST 3: Negative critique (no reasoning_effort) ===")
test_model("flash", "deepseek-v4-flash", negative_system, negative_msg,
           temperature=0.7, max_tokens=1024, stream=False)
test_model("pro", "deepseek-v4-pro", negative_system, negative_msg,
           temperature=0.7, max_tokens=1024, stream=False)


# Test 3: Simple affirmative prompt
affirmative_system = (
    "You are a Wordle proposer. The Judge proposed a guess and the "
    "Critic has identified issues. Consider both perspectives and "
    "propose a guess with your reasoning. "
    "End your response with the 5-letter word you propose."
)

affirmative_msg = (
    f"{strategy}\n\n"
    f"Judge's proposal guess: crane\n"
    f"Judge's reasoning: CRANE tests common letters C, R, A, N, E.\n\n"
    f"Critique:\n"
    f"CRANE wastes the 'C' which is less common. Consider using SALET instead."
)

print("=== TEST 4: Affirmative proposer (no reasoning_effort) ===")
test_model("flash", "deepseek-v4-flash", affirmative_system, affirmative_msg,
           temperature=0.7, max_tokens=1024, stream=False)
test_model("pro", "deepseek-v4-pro", affirmative_system, affirmative_msg,
           temperature=0.7, max_tokens=1024, stream=False)

print("\n=== Done ===")
