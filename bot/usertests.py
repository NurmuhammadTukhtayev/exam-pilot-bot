"""Global and personal tests: saving, updating, renaming, deleting, group shares, and who may use what.

Kinds of tests:
  global - owner_id is None. Created by admins (bot upload) or the docs-folder import. Everyone sees them.
  mine   - owned by the user.
  group  - another user's test, shared with a Telegram group the user is a member of.

No Telegram code here: group membership is checked through an `is_member(chat_id, user_id)` function
the caller passes in (see bot/access.py).
"""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from bot.models import GroupChat, Option, Question, Theme, ThemeShare
from bot.services import ThemeInfo
from bot.testfile import ParsedQuestion

MAX_TESTS_PER_USER = 20
NAME_MAX = 100

KIND_GLOBAL, KIND_MINE, KIND_GROUP = "global", "mine", "group"

IsMember = Callable[[int, int], Awaitable[bool]]


class TestError(Exception):
    """A rule was broken; `code` is shown to the user as a translated message."""

    __test__ = False  # not a pytest test class

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass
class ImportStats:
    added: int = 0
    updated: int = 0
    unchanged: int = 0
    deactivated: int = 0


# ---------------------------------------------------------------- questions

def _sync_options(question: Question, option_texts: list[str]) -> bool:
    """Update options in place by position so option ids (referenced by history) stay stable."""
    changed = False
    by_position = {o.position: o for o in question.options}
    for position, text in enumerate(option_texts):
        is_correct = position == 0
        option = by_position.get(position)
        if option is None:
            question.options.append(Option(text=text, position=position, is_correct=is_correct))
            changed = True
        elif option.text != text or option.is_correct != is_correct:
            option.text, option.is_correct = text, is_correct
            changed = True
    for option in list(question.options):
        if option.position >= len(option_texts):
            question.options.remove(option)
            changed = True
    return changed


async def sync_questions(db: AsyncSession, theme: Theme, questions: list[ParsedQuestion]) -> ImportStats:
    """Make the theme's questions match `questions`, matched by text. Removed ones are deactivated (history kept)."""
    stats = ImportStats()
    existing = {
        q.text: q
        for q in await db.scalars(
            select(Question).where(Question.theme_id == theme.id).options(selectinload(Question.options))
        )
    }
    for pq in questions:
        question = existing.pop(pq.text, None)
        if question is None:
            question = Question(theme_id=theme.id, text=pq.text, source_row=pq.source_row, options=[])
            _sync_options(question, pq.options)
            db.add(question)
            stats.added += 1
            continue
        changed = _sync_options(question, pq.options)
        if not question.is_active or question.source_row != pq.source_row:
            changed = True
        question.is_active, question.source_row = True, pq.source_row
        if changed:
            stats.updated += 1
        else:
            stats.unchanged += 1
    for question in existing.values():
        if question.is_active:
            question.is_active = False
            stats.deactivated += 1
    await db.commit()
    return stats


# ---------------------------------------------------------------- names

def clean_name(raw: str | None) -> str | None:
    value = " ".join((raw or "").split())
    if not 1 <= len(value) <= NAME_MAX or value.startswith("/"):
        return None
    return value


async def name_taken(db: AsyncSession, name: str, owner_id: int | None, exclude_id: int | None = None) -> bool:
    """Same name (case-insensitive) among the owner's active tests, or among global tests if owner_id is None."""
    query = select(Theme.id).where(Theme.is_active, func.lower(Theme.name) == name.lower())
    query = query.where(Theme.owner_id.is_(None) if owner_id is None else Theme.owner_id == owner_id)
    if exclude_id is not None:
        query = query.where(Theme.id != exclude_id)
    return await db.scalar(query.limit(1)) is not None


# ---------------------------------------------------------------- create / change

async def count_owned(db: AsyncSession, owner_id: int) -> int:
    return await db.scalar(select(func.count(Theme.id)).where(Theme.owner_id == owner_id, Theme.is_active))


async def create_test(
    db: AsyncSession, owner_id: int | None, name: str, questions: list[ParsedQuestion], source_file: str | None,
    limit: int | None = MAX_TESTS_PER_USER,
) -> Theme:
    """owner_id None = global test. `limit` None = no per-user limit (admins)."""
    clean = clean_name(name)
    if clean is None:
        raise TestError("bad_name")
    if await name_taken(db, clean, owner_id):
        raise TestError("name_taken")
    if owner_id is not None and limit is not None and await count_owned(db, owner_id) >= limit:
        raise TestError("too_many_tests")
    theme = Theme(name=clean, owner_id=owner_id, source_file=source_file, is_active=True)
    db.add(theme)
    await db.flush()
    await sync_questions(db, theme, questions)
    return theme


async def get_global_by_name(db: AsyncSession, name: str) -> Theme | None:
    return await db.scalar(
        select(Theme).where(Theme.owner_id.is_(None), Theme.name == name).order_by(Theme.id).limit(1)
    )


async def replace_questions(
    db: AsyncSession, theme: Theme, questions: list[ParsedQuestion], source_file: str | None
) -> ImportStats:
    theme.source_file = source_file
    return await sync_questions(db, theme, questions)


async def rename(db: AsyncSession, theme: Theme, name: str) -> Theme:
    clean = clean_name(name)
    if clean is None:
        raise TestError("bad_name")
    if await name_taken(db, clean, theme.owner_id, exclude_id=theme.id):
        raise TestError("name_taken")
    theme.name = clean
    await db.commit()
    return theme


async def delete(db: AsyncSession, theme: Theme) -> None:
    """Hide the test everywhere (shares included); past results stay in history."""
    theme.is_active = False
    await db.commit()


async def set_owner(db: AsyncSession, theme: Theme, owner_id: int | None) -> Theme:
    """Admins: make a test global (owner None) or personal (owner = the admin)."""
    if await name_taken(db, theme.name, owner_id, exclude_id=theme.id):
        raise TestError("name_taken")
    theme.owner_id = owner_id
    await db.commit()
    return theme


async def get_active_theme(db: AsyncSession, theme_id: int) -> Theme | None:
    return await db.scalar(select(Theme).where(Theme.id == theme_id, Theme.is_active))


def can_manage(theme: Theme, user_id: int, is_admin: bool) -> bool:
    """Owners manage their tests; admins manage global ones."""
    return theme.owner_id == user_id or (theme.owner_id is None and is_admin)


# ---------------------------------------------------------------- group shares

async def share(db: AsyncSession, theme: Theme, chat_id: int, user_id: int) -> bool:
    """Share a personal test with a group. Returns False if it was already shared there."""
    if theme.owner_id is None:
        raise TestError("global_not_shared")  # global tests are already available everywhere
    exists = await db.scalar(
        select(ThemeShare.id).where(ThemeShare.theme_id == theme.id, ThemeShare.chat_id == chat_id)
    )
    if exists:
        return False
    db.add(ThemeShare(theme_id=theme.id, chat_id=chat_id, shared_by=user_id))
    await db.commit()
    return True


async def unshare(db: AsyncSession, theme_id: int, chat_id: int) -> bool:
    share_row = await db.scalar(
        select(ThemeShare).where(ThemeShare.theme_id == theme_id, ThemeShare.chat_id == chat_id)
    )
    if share_row is None:
        return False
    await db.delete(share_row)
    await db.commit()
    return True


async def shares_of(db: AsyncSession, theme_id: int) -> list[GroupChat]:
    """Groups a test is shared with."""
    return list(await db.scalars(
        select(GroupChat).join(ThemeShare, ThemeShare.chat_id == GroupChat.id)
        .where(ThemeShare.theme_id == theme_id).order_by(GroupChat.title)
    ))


# ---------------------------------------------------------------- listing & access

def _info_query():
    """Active tests with their number of active questions (tests without questions are left out)."""
    return (
        select(Theme.id, Theme.name, Theme.owner_id, func.count(Question.id))
        .join(Question, (Question.theme_id == Theme.id) & Question.is_active)
        .where(Theme.is_active)
        .group_by(Theme.id, Theme.name, Theme.owner_id)
        .order_by(Theme.name)
    )


def _infos(rows, kind: str | None = None, user_id: int | None = None) -> list[ThemeInfo]:
    infos = []
    for theme_id, name, owner_id, count in rows:
        k = kind or (KIND_GLOBAL if owner_id is None else KIND_MINE if owner_id == user_id else KIND_GROUP)
        infos.append(ThemeInfo(id=theme_id, name=name, question_count=count, owner_id=owner_id, kind=k))
    return infos


async def owned_tests(db: AsyncSession, owner_id: int) -> list[ThemeInfo]:
    return _infos(await db.execute(_info_query().where(Theme.owner_id == owner_id)), KIND_MINE)


async def tests_for_chat(db: AsyncSession, chat_id: int) -> list[ThemeInfo]:
    """What a group can use: global tests + tests shared with that group."""
    globals_ = _infos(await db.execute(_info_query().where(Theme.owner_id.is_(None))), KIND_GLOBAL)
    shared = _infos(await db.execute(
        _info_query().join(ThemeShare, ThemeShare.theme_id == Theme.id).where(ThemeShare.chat_id == chat_id)
    ), KIND_GROUP)
    return globals_ + [t for t in shared if t.owner_id is not None]


async def shared_with_chat(db: AsyncSession, chat_id: int) -> list[ThemeInfo]:
    """Only the personal tests shared with a group (for /removetest)."""
    rows = await db.execute(
        _info_query().join(ThemeShare, ThemeShare.theme_id == Theme.id).where(ThemeShare.chat_id == chat_id)
    )
    return _infos(rows, KIND_GROUP)


async def allowed_in_chat(db: AsyncSession, theme_id: int, chat_id: int) -> bool:
    return any(t.id == theme_id for t in await tests_for_chat(db, chat_id))


async def _member_chats(db: AsyncSession, user_id: int, is_member: IsMember) -> set[int]:
    """Groups the user is in that have other people's tests shared with them."""
    chat_ids = await db.scalars(
        select(ThemeShare.chat_id).join(Theme, Theme.id == ThemeShare.theme_id)
        .where(Theme.is_active, Theme.owner_id.is_not(None), Theme.owner_id != user_id)
        .distinct()
    )
    return {chat_id for chat_id in chat_ids if await is_member(chat_id, user_id)}


async def accessible_tests(db: AsyncSession, user_id: int, is_member: IsMember) -> list[ThemeInfo]:
    """Everything the user may use: global, then their own, then shared with their groups (each A-Z)."""
    globals_ = _infos(await db.execute(_info_query().where(Theme.owner_id.is_(None))), KIND_GLOBAL)
    mine = await owned_tests(db, user_id)
    chats = await _member_chats(db, user_id, is_member)
    group: list[ThemeInfo] = []
    if chats:
        rows = await db.execute(
            _info_query().join(ThemeShare, ThemeShare.theme_id == Theme.id)
            .where(ThemeShare.chat_id.in_(chats), Theme.owner_id.is_not(None), Theme.owner_id != user_id)
        )
        seen: set[int] = set()
        for info in _infos(rows, KIND_GROUP):
            if info.id not in seen:  # shared with several of the user's groups
                seen.add(info.id)
                group.append(info)
    return globals_ + mine + group


async def usable_test(db: AsyncSession, theme_id: int, user_id: int, is_member: IsMember) -> ThemeInfo | None:
    """The test if this user may use it (practice, exam, top results), else None."""
    rows = list(await db.execute(_info_query().where(Theme.id == theme_id)))
    if not rows:
        return None
    info = _infos(rows, user_id=user_id)[0]
    if info.kind in (KIND_GLOBAL, KIND_MINE):
        return info
    chat_ids = await db.scalars(select(ThemeShare.chat_id).where(ThemeShare.theme_id == theme_id))
    for chat_id in chat_ids:
        if await is_member(chat_id, user_id):
            return info
    return None
