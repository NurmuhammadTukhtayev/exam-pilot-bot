import json
import time

import httpx
import pytest

from bot import services as svc
from bot.config import Settings
from bot.models import User
from webapp.auth import InitDataError, sign_init_data, validate_init_data
from webapp.main import create_app

TOKEN = "123456:TEST-token"


def init_data(user_id=42, first_name="Ali", auth_date=None, token=TOKEN):
    fields = {
        "auth_date": str(int(auth_date or time.time())),
        "query_id": "AAH",
        "user": json.dumps({"id": user_id, "first_name": first_name, "language_code": "en"}),
    }
    return sign_init_data(fields, token)


def make_client(sessionmaker, members: dict[int, set[int]] | None = None, **settings_overrides):
    """`members`: fake Telegram group membership {chat_id: {user ids}} for tests shared with groups."""
    settings = Settings(bot_token=TOKEN, database_url="", exam_question_count=25, **settings_overrides)

    async def is_member(chat_id: int, user_id: int) -> bool:
        return user_id in (members or {}).get(chat_id, set())

    app = create_app(settings, sessionmaker, is_member=is_member)
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


def auth(user_id=42):
    return {"Authorization": f"tma {init_data(user_id)}"}


async def register(client, sessionmaker, user_id=42, name="Ali Valiyev", group="G1"):
    h = auth(user_id)
    assert (await client.post("/api/language", json={"language": "en"}, headers=h)).status_code == 200
    me = (await client.post("/api/register", json={"full_name": name, "group_name": group}, headers=h)).json()
    assert me["registered"] is False and me["registration_step"] == "phone"
    # The phone arrives through the bot (requestContact -> contact message -> bot.handlers.on_contact).
    async with sessionmaker() as db:
        user = await db.get(User, user_id)
        await svc.update_registration(db, user, phone="+998901234567")
    me = (await client.get("/api/me", headers=h)).json()
    assert me["registered"] is True
    return h


# ---------------------------------------------------------------- initData validation

def test_validate_init_data():
    user = validate_init_data(init_data(), TOKEN, max_age=3600)
    assert user["id"] == 42
    with pytest.raises(InitDataError):
        validate_init_data(init_data(token="other:token"), TOKEN, max_age=3600)
    with pytest.raises(InitDataError):
        validate_init_data(init_data(auth_date=time.time() - 7200), TOKEN, max_age=3600)
    with pytest.raises(InitDataError):
        validate_init_data(init_data().replace("Ali", "Bob"), TOKEN, max_age=3600)
    with pytest.raises(InitDataError):
        validate_init_data("", TOKEN, max_age=3600)


async def test_auth_required_and_dev_fallback(sessionmaker):
    async with make_client(sessionmaker) as c:
        assert (await c.get("/api/me")).status_code == 401
        bad = {"Authorization": "tma " + init_data(token="x:y")}
        assert (await c.get("/api/me", headers=bad)).status_code == 401
        assert (await c.get("/api/me", headers=auth())).json()["id"] == 42
        assert (await c.get("/")).status_code == 200  # static index served without auth
    async with make_client(sessionmaker, webapp_dev_user_id=7) as c:
        assert (await c.get("/api/me")).json()["id"] == 7


# ---------------------------------------------------------------- account

async def test_registration_gate_and_validation(seeded):
    async with make_client(seeded) as c:
        h = auth()
        assert (await c.get("/api/themes", headers=h)).json() == {"detail": "not_registered"}
        r = await c.post("/api/register", json={"full_name": "x", "group_name": "G"}, headers=h)
        assert r.status_code == 400 and r.json()["detail"] == "invalid_name"
        r = await c.post("/api/register", json={"full_name": "Ali Valiyev", "group_name": " "}, headers=h)
        assert r.json()["detail"] == "invalid_group"
        await register(c, seeded)
        assert len((await c.get("/api/themes", headers=h)).json()) == 3


async def test_logout_login_and_edit(seeded):
    async with make_client(seeded) as c:
        h = await register(c, seeded)
        theme_id = (await c.get("/api/themes", headers=h)).json()[0]["id"]
        await c.post("/api/quiz", json={"theme_id": theme_id, "mode": "exam"}, headers=h)

        me = (await c.post("/api/logout", headers=h)).json()
        assert me["logged_in"] is False and me["active_session"] is None  # logout stops the test
        assert (await c.get("/api/themes", headers=h)).json() == {"detail": "logged_out"}
        assert (await c.post("/api/login", headers=h)).json()["logged_in"] is True

        me = (await c.post("/api/profile/edit", headers=h)).json()
        assert me["registered"] is False and me["phone"] == "+998901234567"
        me = (await c.post("/api/register", json={"full_name": "New Name", "group_name": "G2"}, headers=h)).json()
        assert me["registered"] is True and me["full_name"] == "New Name"


# ---------------------------------------------------------------- quiz

async def test_practice_flow(seeded):
    async with make_client(seeded) as c:
        h = await register(c, seeded)
        theme_id = (await c.get("/api/themes", headers=h)).json()[0]["id"]
        state = (await c.post("/api/quiz", json={"theme_id": theme_id, "mode": "practice", "count": 3},
                              headers=h)).json()
        assert state["total"] == 3 and state["correct_count"] == 0
        assert set(state["question"]) == {"position", "text", "options", "number"}  # nothing reveals the answer

        for _ in range(3):
            q = state["question"]
            r = await c.post(f"/api/quiz/{state['id']}/answer", json={"position": q["position"], "option_index": 0},
                             headers=h)
            body = r.json()
            assert set(body["feedback"]) == {"chosen_index", "is_correct", "correct_index"}
            again = await c.post(f"/api/quiz/{state['id']}/answer",
                                 json={"position": q["position"], "option_index": 0}, headers=h)
            assert again.status_code == 409
            state = body["state"]
        assert state["status"] == "finished" and state["question"] is None

        summary = (await c.get(f"/api/quiz/{state['id']}/summary", headers=h)).json()
        assert summary["total"] == 3 and summary["mistakes"] == []  # review is exam-only
        assert len((await c.get("/api/results", headers=h)).json()) == 1


async def test_exam_hides_answers_until_finished(seeded):
    async with make_client(seeded) as c:
        h = await register(c, seeded)
        other = await register(c, seeded, user_id=43, name="Bob Jones", group="G2")
        theme_id = (await c.get("/api/themes", headers=h)).json()[0]["id"]
        state = (await c.post("/api/quiz", json={"theme_id": theme_id, "mode": "exam", "count": 3},
                              headers=h)).json()
        assert state["total"] == 25 and state["correct_count"] is None
        assert (await c.get(f"/api/quiz/{state['id']}/summary", headers=h)).status_code == 409
        assert (await c.get(f"/api/quiz/{state['id']}/summary", headers=other)).status_code == 404
        # another user can't answer my exam
        r = await c.post(f"/api/quiz/{state['id']}/answer", json={"position": 0, "option_index": 0}, headers=other)
        assert r.status_code == 409

        for _ in range(25):
            q = state["question"]
            body = (await c.post(f"/api/quiz/{state['id']}/answer",
                                 json={"position": q["position"], "option_index": 1}, headers=h)).json()
            assert body["feedback"] == {"chosen_index": 1}
            state = body["state"]
            if state["question"] is not None:
                assert state["correct_count"] is None

        summary = (await c.get(f"/api/quiz/{state['id']}/summary", headers=h)).json()
        assert summary["status"] == "finished" and summary["base"] == 25
        assert len(summary["mistakes"]) == 25 - summary["correct"]

        board = (await c.get(f"/api/leaderboard/{theme_id}", headers=other)).json()
        assert [e["name"] for e in board["top"]] == ["Ali Valiyev"]
        assert board["top"][0]["is_me"] is False and board["me"] is None
        mine = (await c.get(f"/api/leaderboard/{theme_id}", headers=h)).json()
        assert mine["me"]["rank"] == 1 and mine["top"][0]["is_me"] is True


async def test_stop_returns_partial_summary(seeded):
    async with make_client(seeded) as c:
        h = await register(c, seeded)
        theme_id = (await c.get("/api/themes", headers=h)).json()[0]["id"]
        state = (await c.post("/api/quiz", json={"theme_id": theme_id, "mode": "exam"}, headers=h)).json()
        await c.post(f"/api/quiz/{state['id']}/answer", json={"position": 0, "option_index": 0}, headers=h)
        summary = (await c.post("/api/quiz/stop", headers=h)).json()
        assert summary["status"] == "stopped" and summary["answered"] == 1 and summary["base"] == 1
        assert (await c.get("/api/quiz/active", headers=h)).json() is None
        assert (await c.post("/api/quiz/stop", headers=h)).json() is None


async def test_practice_in_order_api(seeded):
    async with make_client(seeded) as c:
        h = await register(c, seeded)
        theme = (await c.get("/api/themes", headers=h)).json()[0]
        total = theme["question_count"]

        bad = await c.post("/api/quiz", json={"theme_id": theme["id"], "mode": "exam", "start": 1}, headers=h)
        assert bad.status_code == 400 and bad.json()["detail"] == "exam_is_random"
        bad = await c.post("/api/quiz", json={"theme_id": theme["id"], "mode": "practice", "count": 5,
                                              "start": total + 1}, headers=h)
        assert bad.json()["detail"] == "invalid_start"

        state = (await c.post("/api/quiz", json={"theme_id": theme["id"], "mode": "practice", "count": 2,
                                                 "start": 41}, headers=h)).json()
        assert state["start_number"] == 41 and state["question"]["number"] == 41
        for expected_number in (41, 42):
            q = state["question"]
            assert q["number"] == expected_number
            body = (await c.post(f"/api/quiz/{state['id']}/answer",
                                 json={"position": q["position"], "option_index": 0}, headers=h)).json()
            state = body["state"]
        summary = (await c.get(f"/api/quiz/{state['id']}/summary", headers=h)).json()
        assert summary["start_number"] == 41 and summary["next_start"] == 43 and summary["next_count"] == 2

        last = (await c.post("/api/quiz", json={"theme_id": theme["id"], "mode": "practice", "count": 9,
                                                "start": total}, headers=h)).json()
        assert last["total"] == 1                                    # capped at the end of the theme
        await c.post(f"/api/quiz/{last['id']}/answer", json={"position": 0, "option_index": 0}, headers=h)
        assert (await c.get(f"/api/quiz/{last['id']}/summary", headers=h)).json()["next_start"] is None

        random_state = (await c.post("/api/quiz", json={"theme_id": theme["id"], "mode": "practice",
                                                        "count": 2}, headers=h)).json()
        assert random_state["start_number"] is None and random_state["question"]["number"] is None
        results = (await c.get("/api/results", headers=h)).json()
        assert [r["start_number"] for r in results[:2]] == [total, 41]


async def test_personal_and_group_tests_in_the_api(seeded):
    """Kinds in /api/themes, and access rules on quiz + leaderboard."""
    from bot import battle as bt
    from bot import usertests as ut
    from bot.testfile import ParsedQuestion

    questions = [ParsedQuestion(f"Shaxsiy savol {i}?", [f"ha {i}", f"yo'q {i}"], i) for i in range(1, 6)]
    async with make_client(seeded, members={-500: {43}}) as c:
        ali = await register(c, seeded)                                    # user 42
        bob = await register(c, seeded, user_id=43, name="Bob Jones", group="G2")
        carl = await register(c, seeded, user_id=44, name="Carl Gray", group="G3")
        async with seeded() as db:
            await bt.get_or_create_group(db, -500, "Study group")
            private = await ut.create_test(db, 42, "Ali private", questions, "a.txt")
            shared = await ut.create_test(db, 42, "Ali shared", questions, "b.txt")
            await ut.share(db, shared, -500, 42)

        def kinds(items):
            return {t["name"]: t["kind"] for t in items if t["kind"] != "global"}

        assert kinds((await c.get("/api/themes", headers=ali)).json()) == {"Ali private": "mine", "Ali shared": "mine"}
        assert kinds((await c.get("/api/themes", headers=bob)).json()) == {"Ali shared": "group"}   # in the group
        assert kinds((await c.get("/api/themes", headers=carl)).json()) == {}                      # not in it

        start = {"mode": "practice", "count": 3}
        assert (await c.post("/api/quiz", json={**start, "theme_id": shared.id}, headers=bob)).status_code == 200
        for who, theme_id in ((bob, private.id), (carl, shared.id)):
            r = await c.post("/api/quiz", json={**start, "theme_id": theme_id}, headers=who)
            assert r.status_code == 404 and r.json()["detail"] == "theme_not_found"
            assert (await c.get(f"/api/leaderboard/{theme_id}", headers=who)).status_code == 404
        assert (await c.get(f"/api/leaderboard/{shared.id}", headers=bob)).status_code == 200
