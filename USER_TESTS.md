# User tests

Anyone registered can upload their own tests; admins upload global ones. Tests can be shared with
Telegram groups, whose members can then use them.

Status: **built** (all decisions and defaults below, as approved). Code: `bot/testfile.py` (reading
files), `bot/usertests.py` (rules), `bot/mytests.py` (private chat), `bot/group_handlers.py` (`/addtest`,
`/removetest`, share link), `bot/templates.py` (templates), migration `0005`.

## Setup

- Put your Telegram user id in the server's `.env`: `ADMIN_IDS=123456789` (several: comma-separated).
  Send `/myid` to the bot to see your id. Restart the bot (or run the deploy) afterwards.
- Nothing else: the migration runs on start, and existing tests become global.

## Commands

| Where | Command / button | Who |
|---|---|---|
| Private chat | **➕ Add a test**, or just send a `.docx`/`.txt` file | registered users |
| Private chat | **📄 Template** / `/template` | everyone |
| Private chat | test screen: ✏️ Rename · 🔄 Replace file · 📤 Share to a group · 👥 Shares · 🗑 Delete | the owner (admins: global tests too) |
| Private chat | test screen: 🌍 Make global / 👤 Make personal | admins |
| Private chat | `/myid` | everyone |
| Group | `/addtest` | the test's owner |
| Group | `/removetest` | the test's owner or a group admin |

## Decisions you made

| Topic | Decision |
|---|---|
| Kinds of tests | **Global** (admins) and **personal** (any user) |
| Formats | **Word** `.docx` (today's 5-column table) and **TXT** with `?` / `+` / `-` lines |
| Upload | In the **bot's private chat**: send the file, the bot checks it and shows a preview |
| Global tests | **Admins** (Telegram IDs in `.env` → `ADMIN_IDS`) upload via the bot; the bot asks **Global or Personal?** The server `docs` folder import keeps working (always global) |
| "Their group" | **Telegram group chats**. Share with `/addtest` in the group, or with a **Share to a group** button in private chat (Telegram's own group picker) |
| Group members can | Use the test in **group battles** and **practice it privately** (bot + Mini App) while they're members |
| Personal tests support | Practice, Exam, Group battles, Top results (all four) |
| Test name | **Asked after upload**: the file name is suggested, one tap to accept or type another |
| Owner can | Rename, Replace file, Delete, See and undo shares |
| Limits | File ≤ **2 MB**, **4–500** questions, **2–6** options per question, **20** tests per user (admins unlimited) |
| Menu | **One list with icons**: 📚 global, 📘 mine, 📗 shared from a group (same in the Mini App) |
| Templates | The bot sends a ready **.docx** and **.txt** template (📄 Template button / `/template`) |

## TXT format

```
? Savol matni 1
+ To'g'ri javob
- Noto'g'ri javob
- Noto'g'ri javob
- Noto'g'ri javob

? Savol matni 2
+ To'g'ri javob
- Noto'g'ri javob
```

- `?` starts a question, `+` is the correct answer (exactly one), `-` is a wrong answer.
- A question or answer may continue on the next lines (lines that don't start with `?`, `+`, `-`).

## Defaults (approved)

1. ⚠️ **Errors are shown with line/row numbers.** E.g. "Question 12 (line 47): no correct answer
   (+)". If there are errors, nothing is saved; the user fixes the file and sends it again.
2. ⚠️ **TXT encodings:** UTF-8 (normal), UTF-16, and Windows Cyrillic (cp1251) for files saved by
   old Notepad versions.
3. ⚠️ **Battle theme list in a group:** global tests + tests shared with *that* group.
4. ⚠️ **Who can unshare in a group** (`/removetest`): the test's owner or a group admin.
5. ⚠️ **Membership check:** for private practice of a group test, the bot asks Telegram whether
   the user is still in that group, remembering the answer for 10 minutes to stay fast.
6. ⚠️ **Delete** hides the test everywhere (including shared groups); past results stay in history.
   **Replace file** keeps the test, its shares and its leaderboard, and updates the questions.
7. ⚠️ **Names:** a user can't have two of their own tests with the same name; global names are
   unique among global tests. Different users may use the same name.
8. ⚠️ **Mini App:** shows the same list (all three kinds) for practice, exam and top results.
   Uploading and managing tests (rename, replace, delete, share) stay in the bot chat.
9. ⚠️ **No content moderation** for personal tests: only the owner and the groups they share with
   see them. Global tests come only from admins.
10. ⚠️ **Admins can switch** a test between global and personal later (from the test's screen).

## How it would look (bot)

```
📚 Bulutli texnologiyalar (194)
📚 SQL (30)
📘 SQL qo'shimcha (40)
📗 Algoritmlar (25)
[➕ Add a test] [📄 Template]
[🏆 Top] [📊 Results] [👤 Profile]

Tapping 📘 SQL qo'shimcha (your own):
📘 SQL qo'shimcha · 40 questions · shared with: 5-kurs IX
[📘 Practice] [📝 Exam]
[🏆 Top results]
[✏️ Rename] [🔄 Replace file]
[📤 Share to a group] [👥 Shares]
[🗑 Delete] [⬅️ Back]
```

Upload: **➕ Add a test** (or just send a file) → bot checks it →
"✅ 40 questions found. Name: *SQL qo'shimcha*?" [✅ Yes] or type a name → (admins: [🌍 Global] /
[👤 Personal]) → saved.

## Technical outline

- **Data (migration 0005):** `themes` gets `owner_id` (empty = global) and a uniqueness rule per
  owner; new table `theme_shares` (test ↔ Telegram group, who shared it, when). Existing themes
  become global.
- **Parsing:** one module reads both formats into the same structure the docs importer already
  saves (`import_docs.py` logic is reused, so replace-file keeps results valid).
- **Access rule in one place:** "can this user use this test?" = global, or theirs, or shared with
  a group they're in. Used by the bot, the Mini App API and battles.
- **Tests:** parser (both formats, every error case), access rules, upload/rename/replace/delete
  flows with the fake Telegram, group sharing both ways, API visibility.
