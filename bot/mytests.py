"""Private-chat handlers for user tests: upload (.docx/.txt), templates, rename, replace, delete, shares.

Upload flow: the user sends a file -> it's checked (errors listed with row/line numbers, nothing saved)
-> the bot suggests a name (tap to accept, or type another) -> admins choose Global or Personal -> saved.
Callback data starts with "ut:"; typed names are caught before the general text handler (group -1).
"""

import html
from pathlib import Path

from telegram import InlineKeyboardButton as Btn
from telegram import InlineKeyboardMarkup, InputFile, Update
from telegram.ext import (
    Application,
    ApplicationHandlerStop,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from bot import handlers as h
from bot import templates
from bot import testfile as tf
from bot import usertests as ut
from bot.i18n import t

MAX_ERRORS_SHOWN = 10


def esc(text: str) -> str:
    return html.escape(text or "", quote=False)


def _is_admin(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> bool:
    return h._settings(context).is_admin(user_id)


async def _theme_to_manage(update: Update, context: ContextTypes.DEFAULT_TYPE, theme_id: int):
    """The Theme row if this user may manage it (owner, or admin for global tests), else None."""
    async with h._db(context) as db:
        theme = await ut.get_active_theme(db, theme_id)
    uid = update.effective_user.id
    if theme is None or not ut.can_manage(theme, uid, _is_admin(context, uid)):
        return None
    return theme


def format_errors(errors: list[tf.Issue], lang: str) -> str:
    lines = [t(lang, "upload_errors"), ""]
    for issue in errors[:MAX_ERRORS_SHOWN]:
        message = t(lang, f"fileerr_{issue.code}", **issue.detail)
        if issue.where:
            message = f"{t(lang, f'where_{issue.unit}', n=issue.where)}: {message}"
        lines.append(f"• {esc(message)}")
    if len(errors) > MAX_ERRORS_SHOWN:
        lines.append(t(lang, "upload_more_errors", n=len(errors) - MAX_ERRORS_SHOWN))
    return "\n".join(lines)


# ---------------------------------------------------------------- templates & help

async def send_templates(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = await h._lang(update, context)
    chat_id = update.effective_chat.id
    await context.bot.send_document(chat_id, InputFile(templates.template_docx(lang), filename="test-shablon.docx"),
                                    caption=t(lang, "template_docx_caption"), parse_mode="HTML")
    await context.bot.send_document(chat_id, InputFile(templates.template_txt(lang), filename="test-shablon.txt"),
                                    caption=t(lang, "template_txt_caption"), parse_mode="HTML")


async def cmd_template(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if await h.gate(update, context):
        await send_templates(update, context)


async def cmd_myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Shows the user's Telegram id (needed for ADMIN_IDS in .env)."""
    lang = await h._lang(update, context)
    await update.effective_chat.send_message(t(lang, "my_id", id=update.effective_user.id), parse_mode="HTML")


async def show_add_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lang = await h._lang(update, context)
    context.user_data.pop("replace_target", None)
    markup = InlineKeyboardMarkup([
        [Btn(t(lang, "btn_template"), callback_data="ut:tpl")],
        [Btn(t(lang, "menu"), callback_data="menu")],
    ])
    await h._show(update, t(lang, "add_test_prompt", min=tf.MIN_QUESTIONS, max=tf.MAX_QUESTIONS), markup,
                  edit=update.callback_query is not None)


# ---------------------------------------------------------------- upload

async def on_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = await h.gate(update, context)
    if user is None:
        return
    lang = user.language
    document = update.message.document
    filename = document.file_name or "test"
    if document.file_size and document.file_size > tf.MAX_FILE_BYTES:
        parsed = tf.ParsedFile(issues=[tf.Issue("file_too_big", detail={"max_mb": tf.MAX_FILE_BYTES // 2**20})])
    elif Path(filename).suffix.lower() not in tf.SUPPORTED_EXTENSIONS:
        parsed = tf.ParsedFile(issues=[tf.Issue("unsupported_type")])
    else:
        await update.effective_chat.send_message(t(lang, "upload_checking"))
        data = bytes(await (await document.get_file()).download_as_bytearray())
        parsed = tf.parse_upload(filename, data)
    if parsed.errors:
        await update.effective_chat.send_message(format_errors(parsed.errors, lang), parse_mode="HTML")
        return

    pending = {"questions": parsed.questions, "filename": filename}
    replace_id = context.user_data.get("replace_target")
    if replace_id:
        theme = await _theme_to_manage(update, context, replace_id)
        if theme is not None:
            async with h._db(context) as db:
                info = await ut.usable_test(db, theme.id, user.id, h.checker_for(context.application))
            pending["replace"] = theme.id
            context.user_data["upload"] = pending
            markup = InlineKeyboardMarkup([[Btn(t(lang, "btn_replace_yes"), callback_data="ut:repok"),
                                             Btn(t(lang, "btn_cancel"), callback_data=f"theme:{theme.id}")]])
            await update.effective_chat.send_message(
                t(lang, "replace_confirm", name=esc(theme.name), old=info.question_count if info else 0,
                  new=len(parsed.questions)), reply_markup=markup, parse_mode="HTML")
            return

    if not _is_admin(context, user.id):
        async with h._db(context) as db:
            if await ut.count_owned(db, user.id) >= ut.MAX_TESTS_PER_USER:
                await update.effective_chat.send_message(t(lang, "err_too_many_tests", max=ut.MAX_TESTS_PER_USER))
                return
    pending["name"] = (ut.clean_name(tf.theme_name_from_path(Path(filename))) or "Test")[: ut.NAME_MAX]
    context.user_data["upload"] = pending
    context.user_data["awaiting"] = ("test_name",)
    markup = InlineKeyboardMarkup([[Btn(t(lang, "btn_use_name", name=pending["name"]), callback_data="ut:name")],
                                   [Btn(t(lang, "btn_cancel"), callback_data="menu")]])
    await update.effective_chat.send_message(
        t(lang, "ask_test_name", n=len(parsed.questions), name=esc(pending["name"])),
        reply_markup=markup, parse_mode="HTML")


async def _name_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE, name: str) -> None:
    lang = await h._lang(update, context)
    pending = context.user_data.get("upload")
    if not pending or "replace" in pending:
        await update.effective_chat.send_message(t(lang, "err_upload_expired"))
        return
    clean = ut.clean_name(name)
    if clean is None:
        await update.effective_chat.send_message(t(lang, "err_bad_name"))
        return
    pending["name"] = clean
    uid = update.effective_user.id
    if _is_admin(context, uid):
        context.user_data.pop("awaiting", None)
        markup = InlineKeyboardMarkup([[Btn(t(lang, "btn_scope_global"), callback_data="ut:scope:g"),
                                        Btn(t(lang, "btn_scope_personal"), callback_data="ut:scope:p")]])
        await update.effective_chat.send_message(t(lang, "ask_scope"), reply_markup=markup)
        return
    await _save(update, context, owner_id=uid)


async def _save(update: Update, context: ContextTypes.DEFAULT_TYPE, owner_id: int | None) -> None:
    lang = await h._lang(update, context)
    pending = context.user_data.get("upload")
    if not pending or "name" not in pending:
        await update.effective_chat.send_message(t(lang, "err_upload_expired"))
        return
    uid = update.effective_user.id
    try:
        async with h._db(context) as db:
            theme = await ut.create_test(db, owner_id, pending["name"], pending["questions"], pending["filename"],
                                         limit=None if _is_admin(context, uid) else ut.MAX_TESTS_PER_USER)
    except ut.TestError as e:
        if e.code in ("name_taken", "bad_name"):
            context.user_data["awaiting"] = ("test_name",)  # type another name
        await update.effective_chat.send_message(t(lang, f"err_{e.code}", max=ut.MAX_TESTS_PER_USER))
        return
    context.user_data.pop("upload", None)
    context.user_data.pop("awaiting", None)
    await update.effective_chat.send_message(
        t(lang, "test_saved", name=esc(theme.name), n=len(pending["questions"])), parse_mode="HTML")
    await h.on_theme(update, context, theme.id, lang)


async def on_name_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Runs before the general text handler: catches typed test names and new names (rename)."""
    awaiting = context.user_data.get("awaiting")
    if not awaiting or awaiting[0] not in ("test_name", "rename"):
        return  # not for us: the general text handler (group 0) takes it
    text = update.message.text or ""
    if awaiting[0] == "test_name":
        await _name_chosen(update, context, text)
    else:
        await _rename(update, context, awaiting[1], text)
    raise ApplicationHandlerStop


async def _rename(update: Update, context: ContextTypes.DEFAULT_TYPE, theme_id: int, name: str) -> None:
    lang = await h._lang(update, context)
    theme = await _theme_to_manage(update, context, theme_id)
    if theme is None:
        context.user_data.pop("awaiting", None)
        await update.effective_chat.send_message(t(lang, "err_test_gone"))
        return
    try:
        async with h._db(context) as db:
            theme = await ut.rename(db, await ut.get_active_theme(db, theme_id), name)
    except ut.TestError as e:
        await update.effective_chat.send_message(t(lang, f"err_{e.code}", max=ut.MAX_TESTS_PER_USER))
        return  # still awaiting a name
    context.user_data.pop("awaiting", None)
    await update.effective_chat.send_message(t(lang, "renamed", name=esc(theme.name)), parse_mode="HTML")
    await h.on_theme(update, context, theme.id, lang)


# ---------------------------------------------------------------- buttons

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if update.effective_chat is None or update.effective_chat.type != "private":
        await query.answer()
        return
    await query.answer()
    if await h.gate(update, context) is None:
        return
    lang = context.user_data["lang"]
    parts = (query.data or "").split(":")
    action = parts[1] if len(parts) > 1 else ""

    if action == "add":
        await show_add_prompt(update, context)
    elif action == "tpl":
        await send_templates(update, context)
    elif action == "name":
        pending = context.user_data.get("upload") or {}
        await _name_chosen(update, context, pending.get("name", ""))
    elif action == "scope":
        if not _is_admin(context, update.effective_user.id):
            return
        await _save(update, context, owner_id=None if parts[2] == "g" else update.effective_user.id)
    elif action == "repok":
        await _replace(update, context, lang)
    else:
        await _manage(update, context, action, int(parts[2]), parts[3:], lang)


async def _replace(update: Update, context: ContextTypes.DEFAULT_TYPE, lang: str) -> None:
    pending = context.user_data.get("upload") or {}
    theme = await _theme_to_manage(update, context, pending.get("replace", 0)) if pending.get("replace") else None
    if theme is None:
        await update.effective_chat.send_message(t(lang, "err_upload_expired"))
        return
    async with h._db(context) as db:
        stats = await ut.replace_questions(db, await ut.get_active_theme(db, theme.id), pending["questions"],
                                           pending["filename"])
    for key in ("upload", "replace_target"):
        context.user_data.pop(key, None)
    await update.effective_chat.send_message(
        t(lang, "test_replaced", name=esc(theme.name), added=stats.added, updated=stats.updated,
          removed=stats.deactivated), parse_mode="HTML")
    await h.on_theme(update, context, theme.id, lang)


async def _manage(update: Update, context: ContextTypes.DEFAULT_TYPE, action: str, theme_id: int,
                  extra: list[str], lang: str) -> None:
    theme = await _theme_to_manage(update, context, theme_id)
    if theme is None:
        await h._show(update, t(lang, "err_test_gone"),
                      InlineKeyboardMarkup([[Btn(t(lang, "menu"), callback_data="menu")]]), edit=True)
        return
    name = esc(theme.name)
    back = Btn(t(lang, "back"), callback_data=f"theme:{theme_id}")

    if action == "ren":
        context.user_data["awaiting"] = ("rename", theme_id)
        await h._show(update, t(lang, "rename_prompt", name=name), InlineKeyboardMarkup([[back]]), edit=True)
    elif action == "rep":
        context.user_data["replace_target"] = theme_id
        await h._show(update, t(lang, "replace_prompt", name=name), InlineKeyboardMarkup([[back]]), edit=True)
    elif action == "del":
        markup = InlineKeyboardMarkup([[Btn(t(lang, "btn_delete_yes"), callback_data=f"ut:delok:{theme_id}"), back]])
        await h._show(update, t(lang, "delete_confirm", name=name), markup, edit=True)
    elif action == "delok":
        async with h._db(context) as db:
            await ut.delete(db, await ut.get_active_theme(db, theme_id))
        await h._show(update, t(lang, "deleted", name=name), None, edit=True)
        await h.show_main_menu(update, context)
    elif action in ("shr", "uns"):
        async with h._db(context) as db:
            if action == "uns":  # the refreshed list below shows the group gone
                await ut.unshare(db, theme_id, int(extra[0]))
            groups = await ut.shares_of(db, theme_id)
        rows = [[Btn(f"❌ {g.title or g.id}", callback_data=f"ut:uns:{theme_id}:{g.id}")] for g in groups]
        rows.append([back])
        key = "shares_list" if groups else "shares_none"
        await h._show(update, t(lang, key, name=name), InlineKeyboardMarkup(rows), edit=True)
    elif action in ("glob", "pers") and _is_admin(context, update.effective_user.id):
        try:
            async with h._db(context) as db:
                row = await ut.get_active_theme(db, theme_id)
                await ut.set_owner(db, row, None if action == "glob" else update.effective_user.id)
        except ut.TestError as e:
            await update.effective_chat.send_message(t(lang, f"err_{e.code}", max=ut.MAX_TESTS_PER_USER))
            return
        await update.effective_chat.send_message(
            t(lang, "made_global" if action == "glob" else "made_personal", name=name), parse_mode="HTML")
        await h.on_theme(update, context, theme_id, lang)


def register(app: Application) -> None:
    """Call before bot.handlers.register (its catch-all button handler must come after ours)."""
    private = filters.ChatType.PRIVATE
    app.add_handler(MessageHandler(private & filters.TEXT & ~filters.COMMAND, on_name_text), group=-1)
    app.add_handler(CommandHandler("template", cmd_template, filters=private))
    app.add_handler(CommandHandler("myid", cmd_myid, filters=private))
    app.add_handler(MessageHandler(private & filters.Document.ALL, on_document))
    app.add_handler(CallbackQueryHandler(on_callback, pattern=r"^ut:"))
