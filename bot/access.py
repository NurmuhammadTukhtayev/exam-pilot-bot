"""Telegram side of "who may use which test": group membership checks with a short cache.

The rules themselves live in bot/usertests.py; they receive `is_member` from here.
"""

import time

from telegram import Bot, ChatMember
from telegram.error import NetworkError, TelegramError

CACHE_SECONDS = 600  # remember a membership answer for 10 minutes
_MEMBER_STATUSES = (ChatMember.MEMBER, ChatMember.ADMINISTRATOR, ChatMember.OWNER)


class MembershipChecker:
    """Callable `await checker(chat_id, user_id) -> bool`, cached per (chat, user)."""

    def __init__(self, bot: Bot, ttl: float = CACHE_SECONDS, initialize: bool = False):
        """initialize=True: connect the Bot on first use (for a standalone Bot, e.g. in the Mini App).
        The bot process passes its own, already running Bot."""
        self.bot, self.ttl = bot, ttl
        self._needs_init = self._owns_bot = initialize
        self._cache: dict[tuple[int, int], tuple[bool, float]] = {}

    async def close(self) -> None:
        """Release the connection if this checker opened it."""
        if self._owns_bot and not self._needs_init:
            await self.bot.shutdown()

    async def __call__(self, chat_id: int, user_id: int) -> bool:
        key, now = (chat_id, user_id), time.monotonic()
        cached = self._cache.get(key)
        if cached and cached[1] > now:
            return cached[0]
        try:
            if self._needs_init:
                await self.bot.initialize()  # once; if Telegram is unreachable we retry next time
                self._needs_init = False
            member = await self.bot.get_chat_member(chat_id, user_id)
            is_member = member.status in _MEMBER_STATUSES or (
                member.status == ChatMember.RESTRICTED and getattr(member, "is_member", False)
            )
        except NetworkError:
            return False  # Telegram unreachable for a moment: deny now, but ask again next time
        except TelegramError:  # bot removed from the group, group deleted, ...
            is_member = False
        self._cache[key] = (is_member, now + self.ttl)
        return is_member

    def forget(self, chat_id: int, user_id: int) -> None:
        self._cache.pop((chat_id, user_id), None)


def checker_for(application) -> MembershipChecker:
    """The bot's shared checker (one cache per running bot), kept in application.bot_data."""
    checker = application.bot_data.get("membership_checker")
    if checker is None:
        checker = application.bot_data["membership_checker"] = MembershipChecker(application.bot)
    return checker
