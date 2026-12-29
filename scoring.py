"""Give every answer a score from 0 to 1 with plain Python rules, so no model judges another."""
import json
import re
import subprocess
import sys
import tempfile

MARK = "RESULT:"

# Runs in a separate Python process, after the model's code
TEST_CODE = """
import json as _json
_passed = 0
for _arguments, _correct in _json.loads({tests!r}):
    try:
        _found = _json.loads(_json.dumps({function}(*_arguments)))
        _passed += _found == _correct and type(_found) == type(_correct)
    except Exception:
        pass
print({mark!r} + str(_passed))
"""


def without_fence(text):
    """Return what is inside ``` marks, or the whole text if there are none."""
    match = re.search(r"```\w*\n(.*?)(```|$)", text, re.DOTALL)
    return match.group(1) if match else text


def has_word(text, word):
    """True if the word is in the text and not just a part of a longer word or number."""
    return re.search(rf"(?<![\w.]){re.escape(word)}(?!\w|\.\d)", text, re.IGNORECASE) is not None


def score_summary(prompt, answer):
    """Share of the key facts it mentions. A summary that is too long gets half."""
    text = answer.lower()
    missing = [options[0] for options in prompt["must_mention"] if not any(option in text for option in options)]
    score = 1 - len(missing) / len(prompt["must_mention"])
    notes = [f"missing: {', '.join(missing)}"] if missing else []
    words = len(answer.split())
    if words > prompt["max_words"]:
        score /= 2
        notes.append(f"{words} words, the limit was {prompt['max_words']}")
    return score, "; ".join(notes)


def score_coding(prompt, answer):
    """Run the code and return the share of tests it passes."""
    tests = TEST_CODE.format(tests=json.dumps(prompt["tests"]), function=prompt["function"], mark=MARK)
    with tempfile.TemporaryDirectory() as folder:
        try:
            # A separate process, so a crash or an endless loop can't stop our script
            run = subprocess.run([sys.executable, "-I", "-c", without_fence(answer) + "\n" + tests],
                                 cwd=folder, capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return 0, "the code did not finish in 10 seconds"
    if MARK not in run.stdout:
        error = run.stderr.strip().splitlines()
        return 0, f"the code crashed: {error[-1] if error else 'no message'}"
    passed, count = int(run.stdout.rsplit(MARK, 1)[1]), len(prompt["tests"])
    return passed / count, "" if passed == count else f"passed {passed} of {count} tests"


def same(found, correct):
    if isinstance(correct, str) and isinstance(found, str):
        # "desk lamps" and "Desk lamp" both count as correct
        return found.strip().lower().rstrip("s") == correct.lower().rstrip("s")
    if isinstance(correct, list) and isinstance(found, list):
        return len(found) == len(correct) and all(same(f, c) for f, c in zip(found, correct))
    if isinstance(correct, dict) and isinstance(found, dict):
        return found.keys() == correct.keys() and all(same(found[key], correct[key]) for key in correct)
    return type(found) in (int, float) and type(correct) in (int, float) and found == correct or found is correct is None


def score_extraction(prompt, answer):
    """Share of the fields that are correct."""
    try:
        found = json.loads(without_fence(answer))
    except json.JSONDecodeError:
        return 0, "not valid JSON"
    if not isinstance(found, dict):
        return 0, "not a JSON object"
    correct = prompt["answer"]
    wrong = [key for key in correct if key not in found or not same(found[key], correct[key])]
    return 1 - len(wrong) / len(correct), f"wrong: {', '.join(wrong)}" if wrong else ""


def score_question(prompt, answer):
    """1 for a correct answer. Half if it is there but buried in a long reply, because we asked for the answer only."""
    if not any(has_word(answer, option) for option in prompt["accept"]):
        return 0, f"should be: {prompt['accept'][0]}"
    if len(answer.split()) > 15:
        return 0.5, "correct, but did not reply with the answer only"
    return 1, ""


SCORERS = {"summary": score_summary, "coding": score_coding, "extraction": score_extraction, "question": score_question}


def score(prompt, answer):
    """Return (score from 0 to 1, a short note about what was wrong)."""
    points, note = SCORERS[prompt["kind"]](prompt, answer)
    return round(points, 2), note
