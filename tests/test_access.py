from types import SimpleNamespace

from telegram.error import BadRequest, NetworkError

from bot.access import MembershipChecker


class FakeBot:
    def __init__(self, statuses):
        self.statuses = statuses          # {(chat, user): status | exception}
        self.calls, self.initialized = 0, 0

    async def initialize(self):
        self.initialized += 1

    async def shutdown(self):
        pass

    async def get_chat_member(self, chat_id, user_id):
        self.calls += 1
        result = self.statuses[(chat_id, user_id)]
        if isinstance(result, Exception):
            raise result
        return SimpleNamespace(status=result, is_member=result == "restricted")


async def test_statuses_cache_and_errors():
    bot = FakeBot({(1, 10): "member", (1, 11): "left", (1, 12): "administrator", (1, 13): "creator",
                   (1, 14): "restricted", (1, 15): "kicked", (2, 10): BadRequest("Chat not found")})
    check = MembershipChecker(bot, initialize=True)
    assert [await check(1, u) for u in (10, 11, 12, 13, 14, 15)] == [True, False, True, True, True, False]
    assert bot.initialized == 1                       # connected once, on first use
    assert await check(2, 10) is False                # bot no longer in that group
    calls = bot.calls
    assert await check(1, 10) is True and bot.calls == calls          # cached
    check.forget(1, 10)
    assert await check(1, 10) is True and bot.calls == calls + 1      # asked again


async def test_network_errors_are_not_remembered():
    bot = FakeBot({(1, 10): NetworkError("timed out")})
    check = MembershipChecker(bot)
    assert await check(1, 10) is False
    bot.statuses[(1, 10)] = "member"                  # Telegram reachable again
    assert await check(1, 10) is True                 # not stuck on the earlier failure
