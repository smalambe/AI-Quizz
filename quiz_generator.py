"""
AI Quiz Generator - Data Science concepts
Turns course notes into a quiz using the free Gemini API, runs an automatic
verification step that removes questions the notes do not support, and keeps every
verified question in one combined question bank.

Question types: multiple choice (mcq), true/false (tf), short answer (short),
or a mix of all three (mixed).

Setup:   python -m pip install google-genai
         PowerShell:  $env:GEMINI_API_KEY="your-key"
Usage:   python quiz_generator.py notes.txt -n 6 -t mixed     (all three types)
         python quiz_generator.py notes.txt -n 5 -t mcq       (one type: mcq, tf or short)
         python quiz_generator.py notes.txt --no-verify       (skip the verification step)
         python quiz_generator.py --combine                   (add old quiz*.json files to the bank)
         python quiz_generator.py     (then paste notes, finish with Ctrl-Z + Enter on Windows)

Files written:  question_bank.json / question_bank.md  all verified questions, combined
                verification_report.json               verdict for each question of the last run
                ai_usage_log.jsonl                     one line per call to the model
"""
import argparse
import glob
import json
import os
import sys
from datetime import date, datetime

from google import genai
from google.genai import types

MODEL = os.environ.get("QUIZ_MODEL", "gemini-3.5-flash-lite")
VERIFY_MODEL = os.environ.get("QUIZ_VERIFY_MODEL", MODEL)  # can be a different model
LOG_FILE = "ai_usage_log.jsonl"
REPORT_FILE = "verification_report.json"
BANK_FILE = "question_bank.json"
EXPORT_FILE = "question_bank.md"

BASE_PROMPT = """You write quiz questions for a university Data Science course.
Use ONLY the notes the user provides. Return ONLY a JSON array, no other text.
Every item must have a "type" key and an "explanation" key (one or two sentences saying why the answer is correct)."""

MCQ_RULES = """Multiple-choice items ("type": "mcq") have exactly these keys:
  "question": string, "options": list of exactly 4 strings, "answer": integer 0-3 (index of the correct option).
Make exactly one option clearly correct. Make wrong options plausible, not silly."""

TF_RULES = """True/false items ("type": "tf") have exactly these keys:
  "question": one statement for the student to judge, "answer": true or false (a JSON boolean).
Each statement must be clearly true or clearly false according to the notes, with no room for argument.
Make about half of the statements false. Write a false statement by changing one key detail of a true
statement, not by adding something absurd. Do not use words like "always" or "never" as giveaways."""

SHORT_RULES = """Short-answer items ("type": "short") have exactly these keys:
  "question": a question that can be answered in one or two sentences, "answer": the model answer (one or two sentences).
The question must have one specific expected answer that is stated in the notes."""

RULES = {
    "mcq": MCQ_RULES,
    "tf": TF_RULES,
    "short": SHORT_RULES,
    "mixed": "\n".join([MCQ_RULES, TF_RULES, SHORT_RULES, "Use a roughly even mix of the three types."]),
}

VERIFY_PROMPT = """You are a strict reviewer checking quiz questions against course notes.
You get the notes and a numbered list of questions with their marked answers.
Judge each question using ONLY the notes, on three points:
  "supported": the marked answer is clearly supported by the notes
  "clear": the wording is clear and easy to understand
  "one_answer": a multiple-choice question has exactly one defensible correct option;
                a true/false statement is clearly true or clearly false;
                a short-answer question has one specific expected answer
Return ONLY a JSON array with one item per question, like:
{"index": 1, "supported": true, "clear": true, "one_answer": true, "reason": "short reason, required if any value is false"}
Be strict. If the notes do not settle the answer, "supported" is false."""

TYPE_NAMES = {"mcq": ("Multiple choice", "MC"), "tf": ("True/false", "TF"), "short": ("Short answer", "SA")}


# ---------- generation and checking ----------

def strip_fences(text: str) -> str:
    return text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()


def generate_quiz(notes: str, n: int, kind: str) -> list[dict]:
    client = genai.Client()  # reads GEMINI_API_KEY
    response = client.models.generate_content(
        model=MODEL,
        contents=f"Write {n} questions from these notes:\n\n{notes}",
        config=types.GenerateContentConfig(
            system_instruction=BASE_PROMPT + "\n" + RULES[kind],
            response_mime_type="application/json",
        ),
    )
    log_usage(response, "generate", MODEL)
    return parse_quiz(response.text)


def check_question(q) -> bool:
    """True if the question has the structure its type requires (also fills in a missing type)."""
    if not isinstance(q, dict):
        return False
    answer = q.get("answer")
    kind = q.get("type") or ("tf" if isinstance(answer, bool) else "short" if isinstance(answer, str) else "mcq")
    q["type"] = kind
    if not isinstance(q.get("question"), str) or not isinstance(q.get("explanation"), str):
        return False
    if kind == "mcq":
        return (
            isinstance(q.get("options"), list) and len(q["options"]) == 4
            and isinstance(answer, int) and not isinstance(answer, bool) and 0 <= answer <= 3
        )
    if kind == "tf":
        return isinstance(answer, bool)
    if kind == "short":
        return isinstance(answer, str) and bool(answer.strip())
    return False


def parse_quiz(text: str) -> list[dict]:
    """Parse and validate the model output; raise ValueError if it is malformed."""
    quiz = json.loads(strip_fences(text))
    for i, q in enumerate(quiz, 1):
        if not check_question(q):
            raise ValueError(f"Question {i} has the wrong format: {q}")
    return quiz


def describe(i: int, q: dict) -> dict:
    """Question as the reviewer sees it (without our own explanation)."""
    item = {"index": i, "type": q["type"], "question": q["question"]}
    if q["type"] == "mcq":
        item["options"] = q["options"]
        item["marked_answer"] = q["options"][q["answer"]]
    elif q["type"] == "tf":
        item["marked_answer"] = "True" if q["answer"] else "False"
    else:
        item["marked_answer"] = q["answer"]
    return item


def parse_verdicts(text: str, n: int) -> list[dict]:
    """One verdict per question, in order; raise ValueError if the reply is malformed."""
    by_index = {}
    for v in json.loads(strip_fences(text)):
        ok = (
            isinstance(v, dict) and isinstance(v.get("index"), int)
            and all(isinstance(v.get(k), bool) for k in ("supported", "clear", "one_answer"))
        )
        if not ok:
            raise ValueError(f"Bad verdict format: {v}")
        by_index[v["index"]] = v
    missing = [i for i in range(1, n + 1) if i not in by_index]
    if missing:
        raise ValueError(f"No verdict for question(s) {missing}")
    return [by_index[i] for i in range(1, n + 1)]


def verify_quiz(notes: str, quiz: list[dict]) -> list[dict]:
    client = genai.Client()
    items = [describe(i, q) for i, q in enumerate(quiz, 1)]
    response = client.models.generate_content(
        model=VERIFY_MODEL,
        contents=f"NOTES:\n{notes}\n\nQUESTIONS:\n{json.dumps(items, indent=2)}",
        config=types.GenerateContentConfig(
            system_instruction=VERIFY_PROMPT,
            response_mime_type="application/json",
        ),
    )
    log_usage(response, "verify", VERIFY_MODEL)
    return parse_verdicts(response.text, len(quiz))


def passed(verdict: dict) -> bool:
    return verdict["supported"] and verdict["clear"] and verdict["one_answer"]


def log_usage(response, step: str, model: str) -> None:
    entry = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "step": step,
        "model": model,
        "input_tokens": response.usage_metadata.prompt_token_count,
        "output_tokens": response.usage_metadata.candidates_token_count,
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")


# ---------- the combined question bank ----------

def normalise(text: str) -> str:
    return " ".join(text.lower().split())


def load_bank() -> list[dict]:
    try:
        with open(BANK_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return []


def add_to_bank(questions: list[dict], source: str, verification: str) -> int:
    """Add questions that are not in the bank yet. Returns how many were added."""
    bank = load_bank()
    seen = {normalise(q["question"]) for q in bank}
    added = 0
    for q in questions:
        key = normalise(q["question"])
        if key in seen:
            continue
        seen.add(key)
        bank.append({**q, "source": source, "verification": verification, "added": date.today().isoformat()})
        added += 1
    with open(BANK_FILE, "w", encoding="utf-8") as f:
        json.dump(bank, f, indent=2)
    export_bank(bank)
    return added


def export_bank(bank: list[dict]) -> None:
    """Write the whole bank as a readable Markdown file (handy for the report appendix)."""
    lines = ["# Question bank", "", f"{len(bank)} questions in total.", ""]
    for kind, (title, prefix) in TYPE_NAMES.items():
        items = [q for q in bank if q["type"] == kind]
        if not items:
            continue
        lines += [f"## {title} ({len(items)})", ""]
        for i, q in enumerate(items, 1):
            lines += [f"**{prefix}{i}.** {q['question']}", ""]
            if kind == "mcq":
                lines += [f"{letter}) {option}  " for letter, option in zip("ABCD", q["options"])]
                lines += ["", f"Correct answer: {'ABCD'[q['answer']]}. {q['explanation']}"]
            elif kind == "tf":
                lines += [f"Answer: {'True' if q['answer'] else 'False'}. {q['explanation']}"]
            else:
                lines += [f"Model answer: {q['answer']} {q['explanation']}"]
            lines += [f"*From {q['source']}, verification: {q['verification']}*", ""]
    with open(EXPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def combine_saved_quizzes() -> None:
    """Add every quiz*.json file in this folder (from earlier runs) to the bank."""
    total = 0
    for path in sorted(glob.glob("quiz*.json")):
        try:
            with open(path, encoding="utf-8") as f:
                questions = [q for q in json.load(f) if check_question(q)]
        except (OSError, json.JSONDecodeError, TypeError):
            print(f"Skipped {path} (could not read it).")
            continue
        added = add_to_bank(questions, path, "imported from an earlier run")
        print(f"{path}: {added} new question(s) added.")
        total += added
    bank = load_bank()
    print(f"Question bank now holds {len(bank)} questions ({EXPORT_FILE}).")


# ---------- running the quiz ----------

def ask_mcq(q: dict) -> tuple[bool, str | None]:
    for letter, option in zip("ABCD", q["options"]):
        print(f"  {letter}) {option}")
    choice = ""
    while choice not in list("ABCD"):
        choice = input("Your answer (A-D): ").strip().upper()
    return "ABCD".index(choice) == q["answer"], "ABCD"[q["answer"]]


def ask_tf(q: dict) -> tuple[bool, str | None]:
    choice = ""
    while choice not in ("T", "F"):
        choice = input("True or false? (T/F): ").strip().upper()[:1]
    return (choice == "T") == q["answer"], "True" if q["answer"] else "False"


def ask_short(q: dict) -> tuple[bool, str | None]:
    input("Your answer: ")
    print(f"  Model answer: {q['answer']}")
    choice = ""
    while choice not in ("Y", "N"):
        choice = input("Did your answer cover it? (y/n): ").strip().upper()[:1]
    return choice == "Y", None  # short answers are marked by the student


def run_quiz(quiz: list[dict]) -> int:
    labels = {"mcq": "", "tf": "True or false: ", "short": "Short answer: "}
    askers = {"mcq": ask_mcq, "tf": ask_tf, "short": ask_short}
    score = 0
    for i, q in enumerate(quiz, 1):
        print(f"\nQ{i}/{len(quiz)}: {labels[q['type']]}{q['question']}")
        correct, shown = askers[q["type"]](q)
        if correct:
            score += 1
            print("Correct!")
        elif shown:
            print(f"Not quite. Correct answer: {shown}")
        else:
            print("Not quite.")
        print(f"  {q['explanation']}")
    return score


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a quiz from course notes.")
    parser.add_argument("notes_file", nargs="?", help="text file with notes (omit to paste)")
    parser.add_argument("-n", "--num", type=int, default=5, help="number of questions")
    parser.add_argument("-t", "--type", choices=["mcq", "tf", "short", "mixed"], default="mcq",
                        help="question type: mcq (default), tf, short or mixed (all three)")
    parser.add_argument("--no-verify", action="store_true", help="skip the verification step")
    parser.add_argument("--combine", action="store_true",
                        help="add questions from earlier quiz*.json files to the question bank and stop")
    parser.add_argument("--save", help="where to save this run's quiz (default: quiz.json, quiz_tf.json, ...)")
    args = parser.parse_args()

    if args.combine:
        combine_saved_quizzes()
        return

    if args.notes_file:
        with open(args.notes_file, encoding="utf-8") as f:
            notes = f.read()
    else:
        print("Paste your notes, then press Ctrl-D (Ctrl-Z + Enter on Windows):")
        notes = sys.stdin.read()
    if len(notes.strip()) < 50:
        sys.exit("Notes are too short to build a quiz from.")

    try:
        quiz = generate_quiz(notes, args.num, args.type)
    except (json.JSONDecodeError, ValueError) as err:
        sys.exit(f"The model returned an unusable quiz, please run again. ({err})")
    print(f"Generated {len(quiz)} questions.")

    verification = "skipped"
    if not args.no_verify:
        try:
            verdicts = verify_quiz(notes, quiz)
        except (json.JSONDecodeError, ValueError) as err:
            sys.exit(f"Verification failed, please run again or use --no-verify. ({err})")
        kept = [q for q, v in zip(quiz, verdicts) if passed(v)]
        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            json.dump([{"question": q["question"], "kept": passed(v), **v}
                       for q, v in zip(quiz, verdicts)], f, indent=2)
        print(f"Verification kept {len(kept)} of {len(quiz)} questions (details in {REPORT_FILE}).")
        for q, v in zip(quiz, verdicts):
            if not passed(v):
                print(f"  Removed: {q['question']}\n    Reason: {v.get('reason', 'no reason given')}")
        quiz, verification = kept, "passed"
        if not quiz:
            sys.exit("No question passed verification. Try again or use longer notes.")

    save_path = args.save or ("quiz.json" if args.type == "mcq" else f"quiz_{args.type}.json")
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(quiz, f, indent=2)
    added = add_to_bank(quiz, save_path, verification)
    print(f"Quiz saved to {save_path}. {added} new question(s) added to the bank "
          f"({len(load_bank())} in total, see {EXPORT_FILE}).")

    tf_questions = [q for q in quiz if q["type"] == "tf"]
    if tf_questions:
        n_true = sum(q["answer"] for q in tf_questions)
        print(f"True/false split: {n_true} true, {len(tf_questions) - n_true} false.")

    score = run_quiz(quiz)
    print(f"\nFinal score: {score}/{len(quiz)}")


if __name__ == "__main__":
    main()
