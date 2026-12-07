"""User tests through the real handlers with a fake Telegram: upload, name, manage, templates, group sharing."""

from types import SimpleNamespace

from telegram.ext import ApplicationHandlerStop

from bot import group_handlers as gh
from bot import handlers, mytests
from bot import testfile as tf
from bot.config import Settings
from tests.test_group_battle import CHAT_ID, Group, buttons, register, set_english, tg_user
from tests.test_handlers import FakeQuery, Harness


def txt(n: int, tag: str = "Q") -> bytes:
    return "".join(f"? {tag} savol {i}?\n+ to'g'ri {i}\n- xato {i}\n- boshqa {i}\n\n" for i in range(1, n + 1)).encode()


async def send_file(h: Harness, name: str, data: bytes) -> None:
    async def download_as_bytearray():
        return bytearray(data)

    async def get_file():
        return SimpleNamespace(download_as_bytearray=download_as_bytearray)

    document = SimpleNamespace(file_name=name, file_size=len(data), get_file=get_file)
    message = SimpleNamespace(text=None, contact=None, document=document, reply_text=h.chat.send_message)
    update = SimpleNamespace(effective_user=h.user, effective_chat=h.chat, callback_query=None, message=message)
    await mytests.on_document(update, h.context)


async def type_text(h: Harness, text: str) -> None:
    """Like PTB: the user-test name handler (group -1) first; if it doesn't take the text, the general one."""
    update = h._update(text=text)
    try:
        await mytests.on_name_text(update, h.context)
    except ApplicationHandlerStop:
        return
    await handlers.on_text(update, h.context)


async def press_ut(h: Harness, data: str) -> FakeQuery:
    query = FakeQuery(h.chat, data)
    await mytests.on_callback(h._update(query=query), h.context)
    return query


def menu_tests(h: Harness) -> list[str]:
    return [b.text for row in h.last[1].inline_keyboard for b in row if b.callback_data.startswith("theme:")]


async def test_upload_name_manage_delete(seeded):
    h = Harness(seeded)
    await h.register()
    assert [b for b in h.buttons() if b.startswith("ut:")] == ["ut:add", "ut:tpl"]

    # a broken file: errors with line numbers, nothing saved
    await send_file(h, "bad.txt", b"intro\n? Q1\n- a\n- b\n? Q2\n+ a\n+ b\n")
    assert "nothing was saved" in h.last[0]
    assert "Line 1: text before the first question" in h.last[0]
    assert "Line 2: no correct answer" in h.last[0] and "Line 5: more than one correct answer" in h.last[0]

    # a good file: the name is suggested from the file name; accept it
    await send_file(h, "SQL qo'shimcha KT uz.txt", txt(6))
    assert "Found <b>6 questions</b>" in h.last[0] and "SQL qo'shimcha" in h.last[0]
    await press_ut(h, "ut:name")
    assert "saved (6 questions)" in h.chat.sent[-2][0]
    screen, markup = h.last
    assert "👤 Your test" in screen
    test_id = int(next(b for b in buttons_of(markup) if b.startswith("ut:ren:")).split(":")[2])
    assert any(b and "startgroup=share_" in b for b in buttons_of(markup))           # share-to-group link

    # it shows up in the menu with the "mine" icon and works for practice
    await h.press("menu")
    assert "📘 SQL qo'shimcha (6)" in menu_tests(h)
    await h.press(f"count:{test_id}:3")
    assert "Question 1/3" in h.last[0]
    await h.press("stop")

    # a typed name, and a duplicate name
    await send_file(h, "second.txt", txt(4, tag="S"))
    await type_text(h, "SQL QO'SHIMCHA")
    assert "already exists" in h.last[0]
    await type_text(h, "Ikkinchi test")
    assert "«Ikkinchi test» saved" in h.chat.sent[-2][0]

    # rename
    await press_ut(h, f"ut:ren:{test_id}")
    await type_text(h, "SQL advanced")
    assert "New name: «SQL advanced»" in h.chat.sent[-2][0]

    # replace the file: confirm, then counts
    await press_ut(h, f"ut:rep:{test_id}")
    await send_file(h, "v2.txt", txt(4) + txt(2, tag="NEW").replace(b"NEW savol 1", b"NEW savol 9"))
    assert "6 questions now, 6 in the new file" in h.last[0]
    await press_ut(h, "ut:repok")
    assert "+2 new, 0 changed, 2 removed" in h.chat.sent[-2][0]

    # delete
    await press_ut(h, f"ut:del:{test_id}")
    assert "Delete «SQL advanced»?" in h.last[0]
    await press_ut(h, f"ut:delok:{test_id}")
    assert not any("SQL advanced" in name for name in menu_tests(h))
    await h.press(f"theme:{test_id}")
    assert "doesn't exist or was deleted" in h.last[0]


def buttons_of(markup) -> list[str]:
    return [b.callback_data or b.url for row in markup.inline_keyboard for b in row]


async def test_admin_global_upload_templates_and_limit(seeded):
    h = Harness(seeded)
    await h.register()
    settings = h.context.application.bot_data["settings"]
    h.context.application.bot_data["settings"] = Settings(
        bot_token="x", database_url="", exam_question_count=25, admin_ids=frozenset({h.user.id}))

    await send_file(h, "Algoritmlar KT uz.docx", (await template_bytes(h, "docx")))
    await press_ut(h, "ut:name")
    assert "Who is this test for?" in h.last[0]
    await press_ut(h, "ut:scope:g")
    assert "🌍 Global test" in h.last[0]
    assert "ut:pers:" in "".join(h.buttons())                                       # admins can switch back
    await h.press("menu")
    assert "📚 Algoritmlar (5)" in menu_tests(h)

    # templates: two files that both parse without errors
    h.context.application.bot.documents.clear()
    await press_ut(h, "ut:tpl")
    docs = h.context.application.bot.documents
    assert [d[1] for d in docs] == ["test-shablon.docx", "test-shablon.txt"]
    for _, name, content, _caption in docs:
        assert tf.parse_upload(name, content).errors == []

    # the per-user limit (admins don't have one)
    h.context.application.bot_data["settings"] = settings
    from bot import usertests as ut
    from bot.testfile import ParsedQuestion
    async with seeded() as db:
        for i in range(ut.MAX_TESTS_PER_USER):
            await ut.create_test(db, h.user.id, f"T{i}", [ParsedQuestion(f"q{j}", ["a", "b"], j) for j in range(4)],
                                 None)
    await send_file(h, "one-more.txt", txt(4))
    assert f"You already have {ut.MAX_TESTS_PER_USER} tests" in h.last[0]


async def template_bytes(h: Harness, kind: str) -> bytes:
    from bot import templates
    return templates.template_docx("en") if kind == "docx" else templates.template_txt("en")


async def test_group_sharing_and_member_access(seeded):
    # Ali (42) owns a test; Bob (2) is in the group; the group admin is 4
    ali = Harness(seeded)
    await ali.register(name="Ali Valiyev")
    await send_file(ali, "Algoritmlar.txt", txt(5, tag="A"))
    await press_ut(ali, "ut:name")
    test_id = int(next(b for b in ali.buttons() if b.startswith("ut:ren:")).split(":")[2])

    g = Group(seeded, admins={4})
    await set_english(g, tg_user(4, "Admin"))
    await register(seeded, 2, "Bob Jones")
    owner = tg_user(42, "Ali")
    bob = tg_user(2, "Bob")

    # /addtest: only the owner's tests, only the owner may pick
    await g.command(gh.cmd_addtest, owner)
    msg_id, msg = g.bot.last()
    assert buttons(msg["markup"]) == [f"sh:add:{test_id}:42"]
    q = await g.press(bob, f"sh:add:{test_id}:42", msg_id)
    assert q.toasts == ["Only the person who started the battle can do this."]
    await g.press(owner, f"sh:add:{test_id}:42", msg_id)
    assert "now available in this group" in g.bot.messages[(CHAT_ID, msg_id)]["text"]

    # the group's battle list now has it
    await g.command(gh.cmd_battle, owner)
    assert any(cb.startswith(f"bt:theme:{test_id}:") for cb in buttons(g.bot.last()[1]["markup"]))

    # Bob (a member) sees it privately as a group test and can practice; Carl (not a member) can't
    bob_h = Harness(seeded)
    bob_h.user = SimpleNamespace(id=2, username="bob", first_name="Bob", language_code="en")
    bob_h.context.application.bot.members = {CHAT_ID: {2}}
    await bob_h.command(handlers.cmd_start)
    assert "📗 Algoritmlar (5)" in menu_tests(bob_h)
    await bob_h.press(f"count:{test_id}:2")
    assert "Question 1/2" in bob_h.last[0]
    carl_h = Harness(seeded)
    carl_h.user = SimpleNamespace(id=3, username="carl", first_name="Carl", language_code="en")
    await carl_h.register(name="Carl Gray")
    assert not any("Algoritmlar" in name for name in menu_tests(carl_h))
    await carl_h.press(f"count:{test_id}:2")                     # a crafted button doesn't help
    assert "Question" not in carl_h.last[0]

    # /removetest: a plain member can't, the owner (or a group admin) can
    await g.command(gh.cmd_removetest, bob)
    msg_id, msg = g.bot.last()
    q = await g.press(bob, f"sh:rm:{test_id}", msg_id)
    assert q.toasts == ["Only the test's owner or a group admin can do this."]
    await g.press(tg_user(4, "Admin"), f"sh:rm:{test_id}", msg_id)
    assert "was removed from this group" in g.bot.messages[(CHAT_ID, msg_id)]["text"]

    # the "Share to a group" link: /start share_<id> in the group, only for the owner
    ctx = g.context()
    ctx.args = [f"share_{test_id}"]
    await gh.cmd_group_start(g.update(bob), ctx)
    assert "Only the test's owner can do this" in g.bot.last()[1]["text"]
    await gh.cmd_group_start(g.update(owner), ctx)
    assert "now available in this group" in g.bot.last()[1]["text"]
