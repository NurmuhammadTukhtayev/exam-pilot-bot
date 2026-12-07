"""Import test questions from .docx files into the database.

Expected document layout: a table where every row is one question.
    column 1      -> question text
    column 2      -> correct answer
    columns 3..N  -> wrong answers

Each file becomes one theme. The theme name is taken from the file name
("5-Kurs Dasturiy tizimlarni loyihalash KT uz IX.docx" -> "Dasturiy tizimlarni loyihalash")
unless --theme is given.

Re-running is safe: questions are matched by (theme, text). New ones are added, changed
options are updated, and questions that disappeared from the doc are deactivated (not
deleted, so users' past results stay intact).

Usage:
    python import_docs.py                       # import every .docx in ./docs
    python import_docs.py docs/file.docx --theme "My theme"
    python import_docs.py --dry-run             # parse and report only, no DB writes
"""

import argparse
import asyncio
import sys
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from bot import testfile
from bot.config import get_settings
from bot.db import create_engine, create_sessionmaker, init_db
from bot.models import Theme
from bot.testfile import ParsedQuestion, clean_text, theme_name_from_path  # noqa: F401 (re-exported)
from bot.usertests import ImportStats, get_global_by_name, sync_questions


@dataclass
class ParsedDoc:
    path: Path
    theme_name: str
    questions: list[ParsedQuestion] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse_docx(path: Path, theme_name: str | None = None) -> ParsedDoc:
    """Lenient parse for the docs folder: bad rows are skipped and reported as warnings."""
    parsed = testfile.parse_docx(path)
    return ParsedDoc(
        path=path,
        theme_name=theme_name or theme_name_from_path(path),
        questions=parsed.questions,
        warnings=[testfile.describe_en(issue) for issue in parsed.issues],
    )


async def import_parsed(db: AsyncSession, parsed: ParsedDoc) -> ImportStats:
    """Create or update the GLOBAL test with this name (docs-folder files are always global)."""
    theme = await get_global_by_name(db, parsed.theme_name)
    if theme is None:
        theme = Theme(name=parsed.theme_name, owner_id=None)
        db.add(theme)
        await db.flush()
    theme.source_file = parsed.path.name
    theme.is_active = True
    return await sync_questions(db, theme, parsed.questions)


def collect_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            files.extend(sorted(f for f in p.glob("*.docx") if not f.name.startswith("~$")))
        elif p.suffix.lower() == ".docx" and p.exists():
            files.append(p)
        else:
            print(f"skip: {p} (not a .docx file or folder)", file=sys.stderr)
    return files


async def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import test questions from .docx files")
    parser.add_argument("paths", nargs="*", default=["docs"], help=".docx files or folders (default: docs)")
    parser.add_argument("--theme", help="theme name override (only with a single file)")
    parser.add_argument("--database-url", help="override DATABASE_URL")
    parser.add_argument("--dry-run", action="store_true", help="parse only, don't write to the DB")
    args = parser.parse_args(argv)

    files = collect_files(args.paths)
    if not files:
        print("No .docx files found.", file=sys.stderr)
        return 1
    if args.theme and len(files) > 1:
        print("--theme can only be used with a single file.", file=sys.stderr)
        return 1

    parsed_docs = [parse_docx(f, args.theme) for f in files]
    for doc in parsed_docs:
        print(f"[{doc.theme_name}] {doc.path.name}: {len(doc.questions)} questions parsed")
        for w in doc.warnings:
            print(f"    warning: {w}")
    if args.dry_run:
        return 0

    engine = create_engine(args.database_url or get_settings().database_url)
    try:
        await init_db(engine)
        sessionmaker = create_sessionmaker(engine)
        for doc in parsed_docs:
            async with sessionmaker() as db:
                s = await import_parsed(db, doc)
            print(
                f"[{doc.theme_name}] added={s.added} updated={s.updated} "
                f"unchanged={s.unchanged} deactivated={s.deactivated}"
            )
    finally:
        await engine.dispose()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main()))
