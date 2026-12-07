import pytest
from sqlalchemy import func, select

from bot import battle as bt
from bot import services as svc
from bot import usertests as ut
from bot.models import Question
from bot.testfile import ParsedQuestion

ALI, BOB, CARL = 1, 2, 3
GROUP_A, GROUP_B = -1001, -1002


def qs(n: int, tag: str = "q") -> list[ParsedQuestion]:
    return [ParsedQuestion(text=f"{tag} savol {i}?", options=[f"to'g'ri {i}", f"xato {i}", f"xato2 {i}"],
                           source_row=i) for i in range(1, n + 1)]


def members(mapping: dict[int, set[int]]):
    """Fake Telegram membership: {chat_id: {user ids}}."""
    async def is_member(chat_id: int, user_id: int) -> bool:
        return user_id in mapping.get(chat_id, set())
    return is_member


async def users(db):
    for uid in (ALI, BOB, CARL):
        await svc.upsert_user(db, uid, None, f"U{uid}")


async def test_create_names_and_limits(seeded):
    async with seeded() as db:
        await users(db)
        test = await ut.create_test(db, ALI, "  SQL   qo'shimcha ", qs(5), "sql.txt")
        assert test.name == "SQL qo'shimcha" and test.owner_id == ALI
        with pytest.raises(ut.TestError, match="name_taken"):
            await ut.create_test(db, ALI, "sql QO'SHIMCHA", qs(5), "x.txt")      # same owner, any case
        await ut.create_test(db, BOB, "SQL qo'shimcha", qs(5), "x.txt")          # other users may reuse it
        with pytest.raises(ut.TestError, match="name_taken"):
            await ut.create_test(db, None, "bulutli texnologiyalar va taqsimlangan tizimlar", qs(5), None)
        with pytest.raises(ut.TestError, match="bad_name"):
            await ut.create_test(db, ALI, "   ", qs(5), None)
        with pytest.raises(ut.TestError, match="bad_name"):
            await ut.create_test(db, ALI, "/start", qs(5), None)

        for i in range(ut.MAX_TESTS_PER_USER - 1):
            await ut.create_test(db, ALI, f"Test {i}", qs(4), None)
        with pytest.raises(ut.TestError, match="too_many_tests"):
            await ut.create_test(db, ALI, "One too many", qs(4), None)
        await ut.create_test(db, ALI, "Admin has no limit", qs(4), None, limit=None)


async def test_replace_rename_delete_keep_history(seeded):
    async with seeded() as db:
        await users(db)
        test = await ut.create_test(db, ALI, "Mine", qs(6), "v1.txt")
        session = await svc.start_quiz(db, ALI, test.id, svc.PRACTICE, 6)

        new = qs(4) + qs(2, tag="new")                       # questions 5 and 6 removed, 2 new ones
        stats = await ut.replace_questions(db, test, new, "v2.txt")
        assert (stats.added, stats.unchanged, stats.deactivated) == (2, 4, 2)
        active = await db.scalar(select(func.count(Question.id))
                                 .where(Question.theme_id == test.id, Question.is_active))
        assert active == 6 and len(await svc.session_items(db, session.id)) == 6   # old session intact

        await ut.rename(db, test, "Renamed")
        assert (await svc.get_theme(db, test.id)).name == "Renamed"
        await ut.delete(db, test)
        assert await svc.get_theme(db, test.id) is None
        assert await svc.session_summary(db, session.id) is not None                # results still there


async def test_access_rules(seeded):
    async with seeded() as db:
        await users(db)
        await bt.get_or_create_group(db, GROUP_A, "5-kurs IX")
        await bt.get_or_create_group(db, GROUP_B, "Other")
        mine = await ut.create_test(db, ALI, "Ali private", qs(5), None)
        shared = await ut.create_test(db, ALI, "Ali shared", qs(5), None)
        assert await ut.share(db, shared, GROUP_A, ALI) is True
        assert await ut.share(db, shared, GROUP_A, ALI) is False                    # already shared
        assert await ut.share(db, shared, GROUP_B, ALI) is True
        glob = await ut.get_global_by_name(db, "SQL") or (await svc.list_themes(db))[0]

        membership = members({GROUP_A: {BOB}})
        ali_sees = await ut.accessible_tests(db, ALI, membership)
        bob_sees = await ut.accessible_tests(db, BOB, membership)
        carl_sees = await ut.accessible_tests(db, CARL, membership)

        assert {t.kind for t in ali_sees} == {"global", "mine"}
        assert [t.name for t in ali_sees if t.kind == "mine"] == ["Ali private", "Ali shared"]
        assert [(t.name, t.kind) for t in bob_sees if t.kind != "global"] == [("Ali shared", "group")]
        assert [t.kind for t in carl_sees] == ["global"] * len(carl_sees)
        assert sum(t.id == shared.id for t in bob_sees) == 1                      # no duplicate via 2 groups

        assert await ut.usable_test(db, mine.id, BOB, membership) is None
        assert (await ut.usable_test(db, shared.id, BOB, membership)).kind == "group"
        assert (await ut.usable_test(db, glob.id, CARL, membership)).kind == "global"
        # Bob leaves the group -> access gone
        assert await ut.usable_test(db, shared.id, BOB, members({})) is None

        # what a group can use in battles: global + shared with that group
        in_a = await ut.tests_for_chat(db, GROUP_A)
        assert {t.name for t in in_a if t.kind == "group"} == {"Ali shared"}
        assert await ut.allowed_in_chat(db, shared.id, GROUP_A)
        assert not await ut.allowed_in_chat(db, mine.id, GROUP_A)
        assert [g.title for g in await ut.shares_of(db, shared.id)] == ["5-kurs IX", "Other"]

        assert await ut.unshare(db, shared.id, GROUP_A) is True
        assert await ut.usable_test(db, shared.id, BOB, membership) is None
        with pytest.raises(ut.TestError, match="global_not_shared"):
            await ut.share(db, await ut.get_active_theme(db, glob.id), GROUP_A, ALI)

        # a deleted test disappears for the groups too
        await ut.delete(db, shared)
        assert not await ut.allowed_in_chat(db, shared.id, GROUP_B)


async def test_admin_switches_global_and_personal(seeded):
    async with seeded() as db:
        await users(db)
        test = await ut.create_test(db, ALI, "Promote me", qs(5), None)
        assert ut.can_manage(test, ALI, is_admin=False) and not ut.can_manage(test, BOB, is_admin=True)
        await ut.set_owner(db, test, None)
        assert test.is_global and ut.can_manage(test, BOB, is_admin=True)
        assert not ut.can_manage(test, ALI, is_admin=False)                         # now an admin's job
        everyone = await ut.accessible_tests(db, CARL, members({}))
        assert any(t.id == test.id and t.kind == "global" for t in everyone)
        await ut.create_test(db, ALI, "Promote me", qs(5), None)
        with pytest.raises(ut.TestError, match="name_taken"):                      # Ali has that name again
            await ut.set_owner(db, test, ALI)
