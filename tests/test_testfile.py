import io

import docx

from bot import testfile as tf


def _docx_bytes(rows: list[list[str]]) -> bytes:
    document = docx.Document()
    table = document.add_table(rows=0, cols=max(len(r) for r in rows))
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = text
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def codes(parsed: tf.ParsedFile) -> list[tuple[str, int | None]]:
    return [(i.code, i.where) for i in parsed.issues]


GOOD_TXT = """? Birinchi savol?
+ To'g'ri
- Noto'g'ri 1
- Noto'g'ri 2

? Ikkinchi savol
ikki qatorli
+ To'g'ri javob
  davomi
- Noto'g'ri
? Uchinchi
+ A
- B
? To'rtinchi
- B
+ A
- C
- D
- E
- F
"""


def test_txt_valid_file():
    parsed = tf.parse_upload("test.txt", GOOD_TXT.encode("utf-8"))
    assert parsed.errors == []
    assert [q.text for q in parsed.questions] == [
        "Birinchi savol?", "Ikkinchi savol\nikki qatorli", "Uchinchi", "To'rtinchi"]
    assert parsed.questions[1].options == ["To'g'ri javob\ndavomi", "Noto'g'ri"]  # multi-line answer
    assert parsed.questions[3].options[0] == "A"            # the "+" answer is stored first (= correct)
    assert len(parsed.questions[3].options) == 6
    assert [q.source_row for q in parsed.questions] == [1, 6, 11, 14]  # line numbers
    assert parsed.unit == "line"


def test_txt_errors_have_line_numbers():
    text = """Some intro text
? No correct
- a
- b
? Two correct
+ a
+ b
? Only one answer
+ a
? Empty answer
+ a
-
? Duplicate options
+ same
- same
? Duplicate options
+ x
- y
"""
    parsed = tf.parse_txt(text)
    assert codes(parsed) == [
        ("text_before_question", 1),
        ("no_correct", 2),
        ("several_correct", 5),
        ("too_few_options", 8),
        ("empty_option", 10),
        ("duplicate_options", 13),
        ("duplicate_question", 16),
    ]
    assert all(i.unit == "line" for i in parsed.issues)


def test_txt_encodings():
    text = "? Савол\n+ Ҳа\n- Йўқ\n? Q2\n+ a\n- b\n? Q3\n+ a\n- b\n? Q4\n+ a\n- b\n"
    for data in (text.encode("utf-8"), text.encode("utf-8-sig"), text.encode("utf-16")):
        assert tf.parse_upload("t.txt", data).questions[0].text == "Савол"
    cp = "? Вопрос\n+ Да\n- Нет\n".encode("cp1251")                   # old Notepad, Windows Cyrillic
    assert tf.parse_txt(tf.decode_text(cp)).questions[0].options == ["Да", "Нет"]


def test_docx_upload_and_limits():
    ok = _docx_bytes([[f"Q{i}", "right", "wrong", "", ""] for i in range(1, 6)])  # 2 answers + empty cells
    parsed = tf.parse_upload("bank.docx", ok)
    assert parsed.errors == [] and len(parsed.questions) == 5
    assert {i.code for i in parsed.issues} == {"empty_cells"}                       # a note, not an error

    bad = _docx_bytes([
        ["Q1", "", "w", "w"],                     # no correct answer
        ["Q2", "only"],                           # one answer
        ["Q3", "a", "b", "c", "d", "e", "f", "g"],  # 7 answers
        ["Q4", "a", "a"],                         # duplicate answers
        ["Q4", "a", "b"],                         # duplicate question
        ["Q5" * 600, "a", "b"],                   # question too long
        ["Q6", "a" * 301, "b"],                   # answer too long
    ])
    parsed = tf.parse_upload("bad.docx", bad)
    found = {(i.code, i.where) for i in parsed.errors}
    assert found == {
        ("no_correct", 1), ("too_few_options", 2), ("too_many_options", 3), ("duplicate_options", 4),
        ("duplicate_question", 5), ("question_too_long", 6), ("option_too_long", 7),
    }
    # rows 3, 4, 6 and 7 are parsed (their problems are reported, not dropped) = exactly the minimum of 4
    assert len(parsed.questions) == tf.MIN_QUESTIONS
    assert all(i.unit == "row" for i in parsed.errors if i.where)


def test_upload_rejections():
    assert [i.code for i in tf.parse_upload("bank.pdf", b"x").errors] == ["unsupported_type"]
    big = b"x" * (tf.MAX_FILE_BYTES + 1)
    assert [i.code for i in tf.parse_upload("bank.txt", big).errors] == ["file_too_big"]
    assert [i.code for i in tf.parse_upload("bank.docx", b"not a zip").errors] == ["unreadable"]
    assert [i.code for i in tf.parse_upload("empty.txt", b"\n\n").errors] == ["no_questions"]
    many = "".join(f"? Q{i}\n+ a\n- b\n" for i in range(tf.MAX_QUESTIONS + 1))
    assert "too_many_questions" in [i.code for i in tf.parse_upload("big.txt", many.encode()).errors]
    few = "".join(f"? Q{i}\n+ a\n- b\n" for i in range(3))
    errs = tf.parse_upload("few.txt", few.encode()).errors
    assert [i.code for i in errs] == ["too_few_questions"] and errs[0].detail == {"min": 4, "n": 3}


def test_english_descriptions_for_the_cli():
    issue = tf.Issue("too_many_options", 3, "row", {"max": 6})
    assert tf.describe_en(issue) == "row 3: too many answers (maximum 6)"
    assert tf.describe_en(tf.Issue("no_table")) == "no table found"
