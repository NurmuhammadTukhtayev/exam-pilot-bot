"""Read test files into questions. No database code.

Two formats:

Word (.docx) - one table, one row per question:
    column 1 = question, column 2 = correct answer, columns 3.. = wrong answers (no header row)

Text (.txt) - one block per question:
    ? Question text
    + Correct answer
    - Wrong answer
    - Wrong answer
  A line that doesn't start with ?, + or - continues the previous question or answer.

Every problem is reported as an Issue with a code and the row/line it was found on, so the bot can
show it in the user's language. Uploads must have no errors; the docs-folder import (lenient, as
before) skips bad rows and only prints warnings.
"""

import io
import re
from dataclasses import dataclass, field
from pathlib import Path

import docx

MIN_OPTIONS, MAX_OPTIONS = 2, 6
MIN_QUESTIONS, MAX_QUESTIONS = 4, 500
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_QUESTION_CHARS, MAX_OPTION_CHARS = 1000, 300
SUPPORTED_EXTENSIONS = (".docx", ".txt")

# Issues that are only informational (they never block an upload).
NOTE_CODES = {"empty_cells"}


@dataclass
class ParsedQuestion:
    text: str
    options: list[str]  # options[0] is the correct answer
    source_row: int     # Word: table row; TXT: line where the question starts


@dataclass
class Issue:
    code: str
    where: int | None = None  # row (Word) or line (TXT) number, 1-based
    unit: str = "row"         # "row" or "line"
    detail: dict = field(default_factory=dict)

    @property
    def is_error(self) -> bool:
        return self.code not in NOTE_CODES


@dataclass
class ParsedFile:
    questions: list[ParsedQuestion] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
    unit: str = "row"  # how ParsedQuestion.source_row is counted: "row" (Word) or "line" (TXT)

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if i.is_error]


# English wording, used by the import_docs.py command line (the bot uses translated texts).
ISSUE_TEXT_EN = {
    "no_correct": "no correct answer, skipped",
    "too_few_options": f"fewer than {MIN_OPTIONS} answers, skipped",
    "duplicate_question": "duplicate question, skipped",
    "empty_cells": "empty answer cell(s) ignored",
    "duplicate_options": "two answers are the same",
    "several_correct": "more than one correct answer (+)",
    "empty_question": "empty question",
    "empty_option": "empty answer",
    "text_before_question": "text before the first question (a question must start with '?')",
    "no_table": "no table found",
    "no_questions": "no questions found",
    "too_few_questions": "too few questions (minimum {min})",
    "too_many_questions": "too many questions (maximum {max})",
    "too_many_options": "too many answers (maximum {max})",
    "question_too_long": "question too long (maximum {max} characters)",
    "option_too_long": "answer too long (maximum {max} characters)",
    "unsupported_type": "unsupported file type (use .docx or .txt)",
    "file_too_big": "file too big (maximum {max_mb} MB)",
    "unreadable": "the file can't be read (damaged, or not a real .docx)",
}


def describe_en(issue: Issue) -> str:
    text = ISSUE_TEXT_EN[issue.code].format(**issue.detail)
    return f"{issue.unit} {issue.where}: {text}" if issue.where else text


def clean_text(value: str) -> str:
    lines = (re.sub(r"[ \t ]+", " ", line).strip() for line in value.splitlines())
    return "\n".join(line for line in lines if line)


def theme_name_from_path(path: Path) -> str:
    name = path.stem.replace("_", " ").replace("`", "'")
    name = re.sub(r"^\s*\d+\s*-?\s*kurs\s+", "", name, flags=re.IGNORECASE)
    # "... KT uz IX" (course docs) or just "... KT uz" (non-course docs, e.g. "SQL KT uz.docx")
    name = re.sub(r"\s+KT\s+uz(\s+[IVXLC]+)?\s*$", "", name, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", name).strip() or path.stem


# ---------------------------------------------------------------- Word

def _row_cells(row) -> list[str]:
    """Cell texts of a row, skipping repeats that python-docx yields for merged cells."""
    texts, seen = [], set()
    for cell in row.cells:
        if id(cell._tc) in seen:
            continue
        seen.add(id(cell._tc))
        texts.append(clean_text(cell.text))
    return texts


def parse_docx(source) -> ParsedFile:
    """`source`: a path or the file's bytes."""
    result = ParsedFile()
    try:
        document = docx.Document(io.BytesIO(source) if isinstance(source, (bytes, bytearray)) else str(source))
    except Exception:  # noqa: BLE001 - any failure here means "not a readable .docx"
        result.issues.append(Issue("unreadable"))
        return result
    if not document.tables:
        result.issues.append(Issue("no_table"))
        return result

    seen_texts: set[str] = set()
    row_no = 0
    for table in document.tables:
        for row in table.rows:
            row_no += 1
            cells = _row_cells(row)
            if not cells or not cells[0]:
                continue
            question, raw_options = cells[0], cells[1:]
            options = [o for o in raw_options if o]
            if not raw_options or not raw_options[0]:
                result.issues.append(Issue("no_correct", row_no))
                continue
            if len(options) < MIN_OPTIONS:
                result.issues.append(Issue("too_few_options", row_no))
                continue
            if question in seen_texts:
                result.issues.append(Issue("duplicate_question", row_no))
                continue
            if len(options) != len(raw_options):
                result.issues.append(Issue("empty_cells", row_no))
            if len(set(options)) != len(options):
                result.issues.append(Issue("duplicate_options", row_no))
            seen_texts.add(question)
            result.questions.append(ParsedQuestion(text=question, options=options, source_row=row_no))
    if not result.questions and not result.errors:
        result.issues.append(Issue("no_questions"))
    return result


# ---------------------------------------------------------------- TXT

def decode_text(data: bytes) -> str:
    """UTF-8 (with or without BOM), UTF-16 (BOM), or Windows Cyrillic as a last resort."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1251", errors="replace")


def parse_txt(text: str) -> ParsedFile:
    result = ParsedFile(unit="line")
    seen_texts: set[str] = set()
    current: dict | None = None
    text_before_reported = False

    def finish() -> None:
        if current is None:
            return
        line = current["line"]
        question = clean_text("\n".join(current["text"]))
        correct = [o for o in current["options"] if o["mark"] == "+"]
        wrong = [o for o in current["options"] if o["mark"] == "-"]
        texts = [clean_text("\n".join(o["text"])) for o in correct + wrong]
        if not question:
            result.issues.append(Issue("empty_question", line, "line"))
            return
        if not correct:
            result.issues.append(Issue("no_correct", line, "line"))
            return
        if len(correct) > 1:
            result.issues.append(Issue("several_correct", line, "line"))
            return
        if any(not t for t in texts):
            result.issues.append(Issue("empty_option", line, "line"))
            return
        if len(texts) < MIN_OPTIONS:
            result.issues.append(Issue("too_few_options", line, "line"))
            return
        if question in seen_texts:
            result.issues.append(Issue("duplicate_question", line, "line"))
            return
        if len(set(texts)) != len(texts):
            result.issues.append(Issue("duplicate_options", line, "line"))
        seen_texts.add(question)
        result.questions.append(ParsedQuestion(text=question, options=texts, source_row=line))

    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        marker = line[0]
        if marker == "?":
            finish()
            current = {"line": number, "text": [line[1:].strip()], "options": []}
        elif current is None:
            if not text_before_reported:
                result.issues.append(Issue("text_before_question", number, "line"))
                text_before_reported = True
        elif marker in "+-":
            current["options"].append({"mark": marker, "text": [line[1:].strip()]})
        elif current["options"]:
            current["options"][-1]["text"].append(line)  # continuation of the last answer
        else:
            current["text"].append(line)  # continuation of the question
    finish()
    if not result.questions and not result.errors:
        result.issues.append(Issue("no_questions"))
    return result


# ---------------------------------------------------------------- uploads

def check_limits(parsed: ParsedFile) -> None:
    """Add errors for the upload limits (count of questions, answers per question, text lengths)."""
    u = parsed.unit
    for q in parsed.questions:
        if len(q.options) > MAX_OPTIONS:
            parsed.issues.append(Issue("too_many_options", q.source_row, u, {"max": MAX_OPTIONS}))
        if len(q.text) > MAX_QUESTION_CHARS:
            parsed.issues.append(Issue("question_too_long", q.source_row, u, {"max": MAX_QUESTION_CHARS}))
        if any(len(o) > MAX_OPTION_CHARS for o in q.options):
            parsed.issues.append(Issue("option_too_long", q.source_row, u, {"max": MAX_OPTION_CHARS}))
    count = len(parsed.questions)
    if 0 < count < MIN_QUESTIONS:
        parsed.issues.append(Issue("too_few_questions", detail={"min": MIN_QUESTIONS, "n": count}))
    if count > MAX_QUESTIONS:
        parsed.issues.append(Issue("too_many_questions", detail={"max": MAX_QUESTIONS, "n": count}))


def parse_upload(filename: str, data: bytes) -> ParsedFile:
    """Parse an uploaded file and apply the upload limits. Usable only if `.errors` is empty."""
    extension = Path(filename or "").suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return ParsedFile(issues=[Issue("unsupported_type")])
    if len(data) > MAX_FILE_BYTES:
        return ParsedFile(issues=[Issue("file_too_big", detail={"max_mb": MAX_FILE_BYTES // (1024 * 1024)})])
    parsed = parse_docx(data) if extension == ".docx" else parse_txt(decode_text(data))
    check_limits(parsed)
    return parsed
