# Change Debate Protocol

## Goal

Modify the debate protocol from the current single-pass flow to a multi-iteration loop where:
1. **Judge initiates** with a guess and reasoning
2. **Negative** critiques the Judge's proposal
3. **Affirmative** defends/counter-proposes
4. **Judge** reviews the debate and decides: continue debating or make a final guess
5. If "continue", iterate back to negative step
6. If "guess", the Judge outputs the final word

## Changes Required

### 1. Rename/Update Callable Signatures

The current three callables need to change:

**Current:**
- `negative_fn(state_dict, strategy) -> critique`
- `affirmative_fn(state_dict, strategy, critique) -> (guess, argument)`
- `judge_fn(state_dict, strategy, transcript) -> guess` (single string, no reasoning)

**New:**
- `judge_fn(state_dict, strategy, transcript) -> (guess, reasoning, decision)` — now returns a tuple of `(guess_str, reasoning_str, decision_str)` where `decision` is `"debate"` or `"guess"`. The Judge is the first speaker per turn.
- `negative_fn(state_dict, strategy, proposal_guess, proposal_reasoning) -> critique` — receives the Judge's proposal as context.
- `affirmative_fn(state_dict, strategy, critique, proposal_guess, proposal_reasoning) -> (guess, argument)` — receives the Judge's proposal + Negative's critique.

The callable type aliases change as follows:
- `JudgeCallable = Callable[[dict, str, list[dict]], tuple[str, str, str]]` — returns `(guess, reasoning, decision)`
- `NegativeCallable = Callable[[dict, str, str, str], str]` — receives `(state, strategy, proposal_guess, proposal_reasoning)`
- `AffirmativeCallable = Callable[[dict, str, str, str, str], tuple[str, str]]` — receives `(state, strategy, critique, proposal_guess, proposal_reasoning)`

### 2. Update `AgentPlayer` Class

#### Constructor
- Add `max_debate_iterations: int = 3` parameter (default = 3)
- Update type hints for the three callables to match new signatures

#### `_debate_turn()` Method — New Loop Logic

```
1. Build strategy context (same as before)
2. Initialize transcript as empty list
3. Judge proposes first:
   - Call judge_fn(state_dict, strategy, transcript)
   - Returns (judge_guess, judge_reasoning, judge_decision)
   - Append {"role": "judge", "guess": judge_guess, "reasoning": judge_reasoning} to transcript
   - iteration = 1
4. Loop while judge_decision == "debate" and iteration <= max_debate_iterations:
   a. Negative critiques the Judge's proposal:
      - Call negative_fn(state_dict, strategy, judge_guess, judge_reasoning)
      - Append {"role": "negative", "guess": judge_guess, "content": critique} to transcript
   b. Affirmative responds:
      - Call affirmative_fn(state_dict, strategy, critique, judge_guess, judge_reasoning)
      - Returns (affirm_guess, affirm_argument)
      - Append {"role": "affirmative", "guess": affirm_guess, "argument": affirm_argument} to transcript
   c. Judge reviews and decides:
      - Call judge_fn(state_dict, strategy, transcript)
      - Returns (judge_guess, judge_reasoning, judge_decision)
      - Append {"role": "judge", "guess": judge_guess, "reasoning": judge_reasoning, "decision": judge_decision} to transcript
   d. iteration += 1
5. Return (judge_guess, affirmative_guess) — same return type as before
```

#### Validation & Fallback (unchanged in `run()`)
The `run()` method's validation logic stays the same: it validates the `judge_guess` returned from `_debate_turn()`. If invalid, falls back to `affirmative_guess`.

#### Verbose Output
Update the verbose debug print to show the iterative debate structure:
```
  --- Debate (iteration 1/3) ---
  Judge (crane): Based on letter frequency...
  Critic: CRANE wastes the 'C'...
  Proposer (salet): SALET covers more common letters...
  Judge (salet): Agreed, making the guess.
  --- End Debate ---
```

### 3. Update `create_deepseek_judge` Factory

The Judge's return changes from a single string `guess` to a tuple `(guess, reasoning, decision)`.

#### New Judge System Prompt
The system prompt needs to instruct the Judge to:
1. Output a 5-letter guess word
2. Provide reasoning for the guess
3. If this is an early iteration and the debate is productive, return `decision="debate"` to continue discussing
4. If confident, return `decision="guess"` to finalize

#### Parsing Strategy
Two approaches — options to present to the user:

**Chosen: Free-text with keyword decision extraction.**

Follow the same DeepSeek protocol as the other agents (free-text, regex extraction). The system prompt instructs the Judge to:
1. Start with either `"Decision: debate"` or `"Decision: guess"` on its own line
2. Then output reasoning and the guess word

Parsing in the factory function:
- `_extract_guess()` via existing regex `\b([a-z]{5})\b` finds the 5-letter word
- `_extract_decision()` via regex `Decision:\s*(debate|guess)` determines the decision
- Full text content = reasoning
- Default decision = `"guess"` (safe fallback — prevents infinite loops)

### 4. Update `create_deepseek_negative` Factory

**New signature:** `negative_fn(state_dict, strategy, proposal_guess, proposal_reasoning) -> critique`

- System prompt updated to reference the Judge's proposal: "Analyze the Judge's proposed guess and the reasoning. Identify weaknesses, risks, or missed opportunities..."
- User message includes the Judge's proposal guess and reasoning.

### 5. Update `create_deepseek_affirmative` Factory

**New signature:** `affirmative_fn(state_dict, strategy, critique, proposal_guess, proposal_reasoning) -> (guess, argument)`

- System prompt updated: "The Judge proposed a guess and the Critic has identified issues. Consider both perspectives and propose a guess with your reasoning."
- User message includes Judge's proposal, critique, and strategy context.

### 6. Update `test_play.py` — All 4 Example Functions

All example functions use dummy callables that must match the new signatures:

- `run_debate_example()` — update `dummy_negative`, `dummy_affirmative`, `dummy_judge` signatures
- `run_debate_example_newbie()` — same
- `run_deepseek_debate_example()` — no change needed (uses factory functions)
- `run_llm_example()` — no change (uses `LlmPlayer`, not `AgentPlayer`)

### 7. Update `docs/llm_architecture.md`

- Document the new iterative debate protocol
- Update all type signatures for the three callables
- Update the protocol flow diagram/steps
- Document the `max_debate_iterations` parameter
- Remove stale references to `include_analysis` parameter of `build_strategy_context`

## Files to Modify

| File | Changes |
|---|---|
| `wordle/agent_player.py` | New `_debate_turn()` loop, new callable type hints, `max_debate_iterations` param |
| `wordle/llm_callables.py` | Update all three factory functions: new signatures, new prompts, new Judge parsing |
| `test_play.py` | Update dummy callables in `run_debate_example()` and `run_debate_example_newbie()` |
| `docs/llm_architecture.md` | Document new protocol, update type signatures, remove stale `include_analysis` docs |

## Files NOT to Modify

- `wordle/words.py` — not involved
- `wordle/strategy.py` — already changed in prior step
- `wordle/api.py` — no changes needed
- `wordle/game.py` — no changes needed
- `wordle/llm_player.py` — no changes needed
- `wordle/cli.py` — no changes needed

## Edge Cases & Notes

1. **Empty transcript on first Judge call**: The first call to `judge_fn` receives an empty transcript. The Judge must still produce a guess even with no prior debate. The factory prompt should handle this.

2. **Judge returns `decision="debate"` but no meaningful critique/affirmative follow**: The loop just iterates again with the new Judge guess/reasoning. This is fine — the debate may be meaningless but won't break.

3. **`max_debate_iterations` default value**: 3 means: iteration 1 (Judge → Negative → Affirmative → Judge), iteration 2 (Judge → Negative → Affirmative → Judge), iteration 3 (Judge → Negative → Affirmative → Judge → forced guess). So at most 3 full debate cycles before the Judge is forced to guess.

4. **Judge decision parsing**: For the JSON approach (Option A), if parsing fails, default to `decision="guess"` to prevent infinite loops.
