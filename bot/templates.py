"""Downloadable templates for user tests (.docx and .txt), with example questions per language.

Both templates parse to the same 5 questions, so a user can send one back unchanged to try uploading.
"""

import io

import docx
from docx.shared import Pt

# (question, correct answer, wrong answers...) - 2 to 6 answers per question are allowed
EXAMPLES = {
    "uz": [
        ("O'zbekistonning poytaxti qaysi shahar?", "Toshkent", "Samarqand", "Buxoro", "Xiva"),
        ("2 + 2 nechaga teng?", "4", "3", "5", "22"),
        ("Bir yilda necha oy bor?", "12", "10", "11", "13"),
        ("Normal bosimda suv necha gradusda qaynaydi?", "100 °C", "90 °C", "80 °C", "120 °C"),
        ("Yer Quyosh atrofida aylanadimi?", "Ha", "Yo'q"),
    ],
    "ru": [
        ("Какой город является столицей Узбекистана?", "Ташкент", "Самарканд", "Бухара", "Хива"),
        ("Сколько будет 2 + 2?", "4", "3", "5", "22"),
        ("Сколько месяцев в году?", "12", "10", "11", "13"),
        ("При какой температуре кипит вода при нормальном давлении?", "100 °C", "90 °C", "80 °C", "120 °C"),
        ("Вращается ли Земля вокруг Солнца?", "Да", "Нет"),
    ],
    "en": [
        ("What is the capital of Uzbekistan?", "Tashkent", "Samarkand", "Bukhara", "Khiva"),
        ("What is 2 + 2?", "4", "3", "5", "22"),
        ("How many months are in a year?", "12", "10", "11", "13"),
        ("At what temperature does water boil at normal pressure?", "100 °C", "90 °C", "80 °C", "120 °C"),
        ("Does the Earth orbit the Sun?", "Yes", "No"),
    ],
}

DOCX_INTRO = {
    "uz": ("Test shabloni (Word)",
           "Har bir qator - bitta savol. 1-ustun: savol. 2-ustun: TO'G'RI javob. Keyingi ustunlar: noto'g'ri "
           "javoblar (2 dan 6 tagacha javob; ortiqcha kataklar bo'sh qolishi mumkin). Sarlavha qatori qo'shmang. "
           "Bot faqat jadvalni o'qiydi, bu matnni o'chirishingiz shart emas."),
    "ru": ("Шаблон теста (Word)",
           "Каждая строка - один вопрос. Столбец 1: вопрос. Столбец 2: ПРАВИЛЬНЫЙ ответ. Следующие столбцы: "
           "неправильные ответы (от 2 до 6 ответов; лишние ячейки можно оставить пустыми). Не добавляйте "
           "строку заголовков. Бот читает только таблицу, этот текст можно не удалять."),
    "en": ("Test template (Word)",
           "Each row is one question. Column 1: the question. Column 2: the CORRECT answer. Next columns: wrong "
           "answers (2 to 6 answers; leave unused cells empty). Don't add a header row. The bot reads only the "
           "table, so you can leave this text."),
}


def template_docx(lang: str) -> bytes:
    examples = EXAMPLES.get(lang, EXAMPLES["uz"])
    title, intro = DOCX_INTRO.get(lang, DOCX_INTRO["uz"])
    document = docx.Document()
    document.add_heading(title, level=1)
    document.add_paragraph(intro)
    table = document.add_table(rows=0, cols=5)
    table.style = document.styles["Table Grid"]
    for row in examples:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            run = cells[i].paragraphs[0].add_run(text)
            run.font.size = Pt(12)
            run.bold = i == 0 or None
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def template_txt(lang: str) -> bytes:
    """'?' question, '+' correct answer, '-' wrong answer; a blank line between questions (UTF-8)."""
    blocks = []
    for question, correct, *wrong in EXAMPLES.get(lang, EXAMPLES["uz"]):
        blocks.append("\n".join([f"? {question}", f"+ {correct}", *(f"- {w}" for w in wrong)]))
    return ("\n\n".join(blocks) + "\n").encode("utf-8")
