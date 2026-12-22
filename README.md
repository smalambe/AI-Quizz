# AI-Based Quiz Generation for Data Science Concepts

A small prototype that turns course notes into quiz questions with the Gemini API, checks the questions against the notes, and runs the quiz in the terminal.

Built for the course *Artificial Intelligence in Business and Society* at Constructor University by Malambe Sebenzile Octavia, Ngwenya Zanele Omphile and Ntshatsha Zizipho Samanthur.

## What it does

1. **Reads** a text file of course notes.
2. **Generates** multiple-choice, true/false and short-answer questions. The model may only use the notes.
3. **Verifies** every question with a second model call (is the answer supported by the notes, is the wording clear, is there one defensible answer) and removes the ones that fail.
4. **Runs the quiz** in the terminal with explanations and a score, and adds every verified question to a combined question bank (`question_bank.json` and `question_bank.md`).

Every call to the model is written to `ai_usage_log.jsonl`, and the verdict for each question is saved in `verification_report.json`.

## Setup

You need Python 3.10 or newer and a free Gemini API key from https://aistudio.google.com.

```
python -m pip install -r requirements.txt
```

Set the key for the current terminal session (PowerShell). Never write it into a file or commit it.

```
$env:GEMINI_API_KEY="your-key-here"
```

On macOS or Linux use `export GEMINI_API_KEY="your-key-here"`.

## Usage

```
python quiz_generator.py sample_notes.txt -n 6 -t mixed
```

| Option | Meaning |
| --- | --- |
| `-n 6` | number of questions to generate |
| `-t mcq / tf / short / mixed` | question type (`mixed` uses all three) |
| `--no-verify` | skip the verification step |
| `--combine` | add questions from earlier `quiz*.json` files to the question bank |

Optional settings: `QUIZ_MODEL` (default `gemini-3.5-flash-lite`), `QUIZ_VERIFY_MODEL` (reviewer model, defaults to the same model) and `QUIZ_FALLBACK_MODEL`. If Google reports that the model is busy, the script retries automatically.

## Files

| File | Purpose |
| --- | --- |
| `quiz_generator.py` | the whole prototype |
| `sample_notes.txt` | a short example input |
| `question_bank.md` / `question_bank.json` | all verified questions we generated |
| `requirements.txt` | Python dependency |

Our own course notes are not included, because they are course material.

## Limitations

- The model that writes a question also reviews it, so it can share its own blind spots. Questions still need a human check.
- Short answers are marked by the student.
- Notes are read from a text file. Extracting text from lecture slides, and topic and difficulty labels, are not built.
- The free tier has rate limits, and Google may use content sent on it, so only use material you are allowed to share.

## AI use

Claude helped plan and write the code and the report. The Gemini API generates and reviews the questions inside the tool.
