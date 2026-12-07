"""Interface texts. Question content itself comes from the DB and is not translated."""

DEFAULT_LANGUAGE = "uz"

LANGUAGES = {
    "uz": "🇺🇿 O'zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
}

TEXTS: dict[str, dict[str, str]] = {
    "choose_language": {
        "uz": "Tilni tanlang:",
        "ru": "Выберите язык:",
        "en": "Choose a language:",
    },
    "welcome": {
        "uz": "Assalomu alaykum, {name}! 👋\nBu bot orqali testlarga tayyorlanishingiz mumkin.\n\n"
              "📘 <b>Amaliyot</b> — istalgan sondagi savollar, javob darhol tekshiriladi.\n"
              "📝 <b>Imtihon</b> — {exam} ta tasodifiy savol, natija oxirida.",
        "ru": "Здравствуйте, {name}! 👋\nЭтот бот поможет подготовиться к тестам.\n\n"
              "📘 <b>Практика</b> — любое количество вопросов, ответ проверяется сразу.\n"
              "📝 <b>Экзамен</b> — {exam} случайных вопросов, результат в конце.",
        "en": "Hello, {name}! 👋\nThis bot helps you prepare for tests.\n\n"
              "📘 <b>Practice</b> — any number of questions, answers are checked instantly.\n"
              "📝 <b>Exam</b> — {exam} random questions, results at the end.",
    },
    "choose_theme": {
        "uz": "Mavzuni tanlang:",
        "ru": "Выберите тему:",
        "en": "Choose a theme:",
    },
    "no_themes": {
        "uz": "Hozircha mavzular yo'q. Administrator savollarni yuklashi kerak.",
        "ru": "Пока нет тем. Администратор должен загрузить вопросы.",
        "en": "No themes yet. An administrator needs to import questions.",
    },
    "choose_mode": {
        "uz": "<b>{theme}</b>\nSavollar soni: {n}\n\nRejimni tanlang:",
        "ru": "<b>{theme}</b>\nКоличество вопросов: {n}\n\nВыберите режим:",
        "en": "<b>{theme}</b>\nQuestions: {n}\n\nChoose a mode:",
    },
    "mode_practice": {"uz": "📘 Amaliyot", "ru": "📘 Практика", "en": "📘 Practice"},
    "mode_exam": {"uz": "📝 Imtihon ({n} ta)", "ru": "📝 Экзамен ({n})", "en": "📝 Exam ({n})"},
    "mode_practice_short": {"uz": "Amaliyot", "ru": "Практика", "en": "Practice"},
    "mode_exam_short": {"uz": "Imtihon", "ru": "Экзамен", "en": "Exam"},
    "choose_count": {
        "uz": "Nechta savol yechmoqchisiz? Tugmani bosing yoki 1 dan {max} gacha son yuboring.",
        "ru": "Сколько вопросов хотите решить? Нажмите кнопку или отправьте число от 1 до {max}.",
        "en": "How many questions? Tap a button or send a number from 1 to {max}.",
    },
    "all_questions": {"uz": "Hammasi ({n})", "ru": "Все ({n})", "en": "All ({n})"},
    "invalid_count": {
        "uz": "Iltimos, 1 dan {max} gacha son yuboring.",
        "ru": "Пожалуйста, отправьте число от 1 до {max}.",
        "en": "Please send a number from 1 to {max}.",
    },
    "question_header": {
        "uz": "{mode} · {theme}\nSavol {i}/{n}",
        "ru": "{mode} · {theme}\nВопрос {i}/{n}",
        "en": "{mode} · {theme}\nQuestion {i}/{n}",
    },
    "correct": {"uz": "✅ To'g'ri!", "ru": "✅ Верно!", "en": "✅ Correct!"},
    "wrong": {
        "uz": "❌ Noto'g'ri. To'g'ri javob: {letter}",
        "ru": "❌ Неверно. Правильный ответ: {letter}",
        "en": "❌ Wrong. Correct answer: {letter}",
    },
    "answer_saved": {
        "uz": "Javobingiz: {letter}",
        "ru": "Ваш ответ: {letter}",
        "en": "Your answer: {letter}",
    },
    "stop": {"uz": "⏹ To'xtatish", "ru": "⏹ Остановить", "en": "⏹ Stop"},
    "stopped": {
        "uz": "Test to'xtatildi.",
        "ru": "Тест остановлен.",
        "en": "Test stopped.",
    },
    "no_active": {
        "uz": "Faol test yo'q.",
        "ru": "Нет активного теста.",
        "en": "No active test.",
    },
    "stale_button": {
        "uz": "Bu savol allaqachon yopilgan.",
        "ru": "Этот вопрос уже закрыт.",
        "en": "This question is already closed.",
    },
    "result_title": {
        "uz": "🏁 <b>Natija</b> — {mode} · {theme}",
        "ru": "🏁 <b>Результат</b> — {mode} · {theme}",
        "en": "🏁 <b>Result</b> — {mode} · {theme}",
    },
    "result_score": {
        "uz": "To'g'ri javoblar: <b>{c}/{n}</b> ({p}%)",
        "ru": "Правильных ответов: <b>{c}/{n}</b> ({p}%)",
        "en": "Correct answers: <b>{c}/{n}</b> ({p}%)",
    },
    "result_answered": {
        "uz": "Javob berilgan: {a}/{n}",
        "ru": "Отвечено: {a}/{n}",
        "en": "Answered: {a}/{n}",
    },
    "review_title": {
        "uz": "📋 <b>Xatolar tahlili</b>",
        "ru": "📋 <b>Разбор ошибок</b>",
        "en": "📋 <b>Mistakes review</b>",
    },
    "review_perfect": {
        "uz": "🎉 Barcha javoblar to'g'ri!",
        "ru": "🎉 Все ответы верные!",
        "en": "🎉 All answers are correct!",
    },
    "review_yours": {"uz": "Sizning javobingiz", "ru": "Ваш ответ", "en": "Your answer"},
    "review_correct": {"uz": "To'g'ri javob", "ru": "Правильный ответ", "en": "Correct answer"},
    "not_answered": {"uz": "javob berilmagan", "ru": "нет ответа", "en": "not answered"},
    "again": {"uz": "🔁 Yana", "ru": "🔁 Ещё раз", "en": "🔁 Again"},
    "menu": {"uz": "🏠 Menyu", "ru": "🏠 Меню", "en": "🏠 Menu"},
    "back": {"uz": "⬅️ Orqaga", "ru": "⬅️ Назад", "en": "⬅️ Back"},
    "continue": {
        "uz": "▶️ Davom etish ({i}/{n})",
        "ru": "▶️ Продолжить ({i}/{n})",
        "en": "▶️ Continue ({i}/{n})",
    },
    "btn_results": {"uz": "📊 Natijalarim", "ru": "📊 Мои результаты", "en": "📊 My results"},
    "btn_language": {"uz": "🌐 Til", "ru": "🌐 Язык", "en": "🌐 Language"},
    "results_title": {
        "uz": "📊 <b>Oxirgi natijalar</b>",
        "ru": "📊 <b>Последние результаты</b>",
        "en": "📊 <b>Recent results</b>",
    },
    "results_empty": {
        "uz": "Hali yakunlangan testlar yo'q.",
        "ru": "Пока нет завершённых тестов.",
        "en": "No finished tests yet.",
    },
    "help": {
        "uz": "/start — bosh menyu\n/stop — joriy testni to'xtatish\n/results — natijalarim\n/top — top natijalar\n"
              "/template — test shabloni (o'z testingizni qo'shish uchun)\n/profile — profil\n"
              "/language — tilni o'zgartirish\n/logout — tizimdan chiqish",
        "ru": "/start — главное меню\n/stop — остановить текущий тест\n/results — мои результаты\n"
              "/top — лучшие результаты\n/template — шаблон теста (чтобы добавить свой)\n/profile — профиль\n"
              "/language — сменить язык\n/logout — выйти",
        "en": "/start — main menu\n/stop — stop the current test\n/results — my results\n/top — top results\n"
              "/template — test template (to add your own test)\n/profile — profile\n"
              "/language — change language\n/logout — log out",
    },
}

TEXTS.update({
    # ---- registration / login
    "reg_intro": {
        "uz": "📝 Botdan foydalanish uchun ro'yxatdan o'ting.",
        "ru": "📝 Чтобы пользоваться ботом, пройдите регистрацию.",
        "en": "📝 Please register to use the bot.",
    },
    "reg_ask_name": {
        "uz": "Ism va familiyangizni kiriting:",
        "ru": "Введите имя и фамилию:",
        "en": "Enter your full name:",
    },
    "reg_invalid_name": {
        "uz": "Ism 3–100 belgidan iborat bo'lishi kerak. Qaytadan kiriting:",
        "ru": "Имя должно содержать 3–100 символов. Введите ещё раз:",
        "en": "The name must be 3–100 characters. Please try again:",
    },
    "reg_ask_phone": {
        "uz": "Telefon raqamingizni yuborish uchun pastdagi tugmani bosing 👇",
        "ru": "Нажмите кнопку ниже, чтобы отправить номер телефона 👇",
        "en": "Tap the button below to share your phone number 👇",
    },
    "reg_share_phone": {"uz": "📱 Raqamni yuborish", "ru": "📱 Отправить номер", "en": "📱 Share phone number"},
    "reg_phone_not_own": {
        "uz": "Iltimos, o'zingizning raqamingizni tugma orqali yuboring.",
        "ru": "Пожалуйста, отправьте свой номер с помощью кнопки.",
        "en": "Please share your own number using the button.",
    },
    "reg_ask_group": {
        "uz": "Guruhingizni kiriting (masalan, 5-kurs IX):",
        "ru": "Введите вашу группу (например, 5-kurs IX):",
        "en": "Enter your group (e.g. 5-kurs IX):",
    },
    "reg_invalid_group": {
        "uz": "Guruh nomi 1–50 belgidan iborat bo'lishi kerak. Qaytadan kiriting:",
        "ru": "Название группы должно содержать 1–50 символов. Введите ещё раз:",
        "en": "The group must be 1–50 characters. Please try again:",
    },
    "reg_done": {
        "uz": "✅ Ro'yxatdan o'tdingiz!",
        "ru": "✅ Регистрация завершена!",
        "en": "✅ You're registered!",
    },
    "logged_out": {
        "uz": "🔒 Siz tizimdan chiqqansiz. Davom etish uchun kiring.",
        "ru": "🔒 Вы вышли из системы. Войдите, чтобы продолжить.",
        "en": "🔒 You're logged out. Log in to continue.",
    },
    "btn_login": {"uz": "🔐 Kirish", "ru": "🔐 Войти", "en": "🔐 Log in"},
    "logout_done": {
        "uz": "👋 Tizimdan chiqdingiz. Qaytish uchun /start bosing.",
        "ru": "👋 Вы вышли. Чтобы вернуться, нажмите /start.",
        "en": "👋 You've logged out. Send /start to log back in.",
    },
    # ---- profile
    "btn_profile": {"uz": "👤 Profil", "ru": "👤 Профиль", "en": "👤 Profile"},
    "profile": {
        "uz": "👤 <b>Profil</b>\n\nIsm: {name}\nTelefon: {phone}\nGuruh: {group}",
        "ru": "👤 <b>Профиль</b>\n\nИмя: {name}\nТелефон: {phone}\nГруппа: {group}",
        "en": "👤 <b>Profile</b>\n\nName: {name}\nPhone: {phone}\nGroup: {group}",
    },
    "btn_edit_profile": {"uz": "✏️ Tahrirlash", "ru": "✏️ Изменить", "en": "✏️ Edit"},
    "btn_logout": {"uz": "🚪 Chiqish", "ru": "🚪 Выйти", "en": "🚪 Log out"},
    # ---- leaderboard
    "btn_top": {"uz": "🏆 Top natijalar", "ru": "🏆 Лучшие результаты", "en": "🏆 Top results"},
    "top_choose_theme": {
        "uz": "🏆 Qaysi mavzu bo'yicha top natijalarni ko'rasiz?",
        "ru": "🏆 Выберите тему для просмотра лучших результатов:",
        "en": "🏆 Choose a theme to see the top results:",
    },
    "top_title": {
        "uz": "🏆 <b>Top natijalar</b> — {theme}\n<i>Imtihon, har bir foydalanuvchining eng yaxshi natijasi</i>",
        "ru": "🏆 <b>Лучшие результаты</b> — {theme}\n<i>Экзамен, лучший результат каждого пользователя</i>",
        "en": "🏆 <b>Top results</b> — {theme}\n<i>Exam, each user's best attempt</i>",
    },
    "top_empty": {
        "uz": "Bu mavzu bo'yicha hali imtihon natijalari yo'q.",
        "ru": "По этой теме пока нет результатов экзамена.",
        "en": "No exam results for this theme yet.",
    },
    "top_you": {
        "uz": "Sizning o'rningiz: <b>{rank}</b> — {c}/{n} ({p}%)",
        "ru": "Ваше место: <b>{rank}</b> — {c}/{n} ({p}%)",
        "en": "Your rank: <b>{rank}</b> — {c}/{n} ({p}%)",
    },
    "top_you_none": {
        "uz": "Siz bu mavzu bo'yicha hali imtihon topshirmagansiz.",
        "ru": "Вы ещё не сдавали экзамен по этой теме.",
        "en": "You haven't taken this exam yet.",
    },
    "btn_webapp": {"uz": "📱 Mini App", "ru": "📱 Mini App", "en": "📱 Mini App"},
    # ---- Mini App only
    "web_open_in_telegram": {
        "uz": "Ilovani Telegram bot orqali oching.",
        "ru": "Откройте приложение через Telegram-бота.",
        "en": "Please open this app from the Telegram bot.",
    },
    "web_error": {
        "uz": "Xatolik yuz berdi. Qayta urinib ko'ring.",
        "ru": "Что-то пошло не так. Попробуйте ещё раз.",
        "en": "Something went wrong. Please try again.",
    },
    "web_retry": {"uz": "Qayta urinish", "ru": "Повторить", "en": "Retry"},
    "web_name_label": {"uz": "Ism va familiya", "ru": "Имя и фамилия", "en": "Full name"},
    "web_group_label": {"uz": "Guruh", "ru": "Группа", "en": "Group"},
    "web_phone_label": {"uz": "Telefon raqam", "ru": "Номер телефона", "en": "Phone number"},
    "web_waiting_phone": {
        "uz": "Telegram raqamingizni tasdiqlashini kutyapmiz…",
        "ru": "Ждём подтверждения номера от Telegram…",
        "en": "Waiting for Telegram to confirm your number…",
    },
    "web_phone_in_chat": {
        "uz": "Telegram versiyangiz ilovadan raqam yuborishni qo'llab-quvvatlamaydi. "
              "Ro'yxatdan o'tishni bot chatida yakunlang.",
        "ru": "Ваша версия Telegram не позволяет отправить номер из приложения. Завершите регистрацию в чате бота.",
        "en": "Your Telegram version can't share contacts from the app. Please finish registration in the bot chat.",
    },
    "web_phone_declined": {
        "uz": "Ro'yxatdan o'tish uchun telefon raqam kerak.",
        "ru": "Для регистрации нужен номер телефона.",
        "en": "A phone number is required to register.",
    },
    "web_continue": {"uz": "Davom etish", "ru": "Продолжить", "en": "Continue"},
    "web_choose_count": {
        "uz": "Nechta savol? (1–{max})",
        "ru": "Сколько вопросов? (1–{max})",
        "en": "How many questions? (1–{max})",
    },
    "web_start": {"uz": "Boshlash", "ru": "Начать", "en": "Start"},
    "web_next": {"uz": "Keyingi", "ru": "Далее", "en": "Next"},
    "web_results_btn": {"uz": "Natijani ko'rish", "ru": "Посмотреть результат", "en": "See result"},
    "web_stop_confirm": {
        "uz": "Testni to'xtatasizmi?",
        "ru": "Остановить тест?",
        "en": "Stop the test?",
    },
    "web_logout_confirm": {
        "uz": "Tizimdan chiqasizmi?",
        "ru": "Выйти из системы?",
        "en": "Log out?",
    },
    "web_time": {"uz": "Vaqt", "ru": "Время", "en": "Time"},
    "web_you": {"uz": "siz", "ru": "вы", "en": "you"},
})

# ---- group battles (group messages use the group's language; popups use the player's)
TEXTS.update({
    "grp_intro": {
        "uz": "👋 Salom! Men test botman. Bu guruhda ⚔️ <b>bellashuv</b> o'tkazish mumkin: hamma bir vaqtda bir xil "
              "{n} ta savolga javob beradi, har biriga {s} soniya. To'g'ri va tez javob ko'proq ball beradi.\n\n"
              "Qatnashish uchun avval men bilan shaxsiy chatda ro'yxatdan o'ting.",
        "ru": "👋 Привет! Я тестовый бот. В этой группе можно провести ⚔️ <b>батл</b>: все одновременно отвечают на "
              "одни и те же {n} вопросов, по {s} секунд на каждый. За верный и быстрый ответ — больше очков.\n\n"
              "Чтобы участвовать, сначала зарегистрируйтесь в личном чате со мной.",
        "en": "👋 Hi! I'm a test bot. This group can play ⚔️ <b>battles</b>: everyone answers the same {n} questions "
              "at the same time, {s} seconds each. Fast correct answers earn more points.\n\n"
              "To play, register in a private chat with me first.",
    },
    "grp_help": {
        "uz": "⚔️ <b>Bellashuv</b>\n/battle — bellashuv boshlash\n/battle_stop — bekor qilish (boshlovchi yoki admin)\n"
              "/addtest — o'z testingizni guruhga ulashish\n/removetest — testni guruhdan olib tashlash "
              "(muallif yoki admin)\n/language — guruh tili (adminlar)\n\n{n} ta savol, har biriga {s} soniya. "
              "To'g'ri javob 500–1000 ball beradi: qanchalik tez bo'lsa, shuncha ko'p.",
        "ru": "⚔️ <b>Батл</b>\n/battle — начать батл\n/battle_stop — отменить (организатор или админ)\n"
              "/addtest — поделиться своим тестом с группой\n/removetest — убрать тест из группы "
              "(автор или админ)\n/language — язык группы (админы)\n\n{n} вопросов, по {s} секунд. "
              "Верный ответ даёт 500–1000 очков: чем быстрее, тем больше.",
        "en": "⚔️ <b>Battle</b>\n/battle — start a battle\n/battle_stop — cancel it (starter or admin)\n"
              "/addtest — share one of your tests with this group\n/removetest — remove a test from this group "
              "(owner or admin)\n/language — group language (admins)\n\n{n} questions, {s} seconds each. "
              "A correct answer gives 500–1000 points: the faster, the more.",
    },
    "btn_battle_new": {"uz": "⚔️ Bellashuv boshlash", "ru": "⚔️ Начать батл", "en": "⚔️ Start battle"},
    "btn_register": {"uz": "📝 Ro'yxatdan o'tish", "ru": "📝 Регистрация", "en": "📝 Register"},
    "battle_need_register": {
        "uz": "{name}, bellashuvni boshlash uchun avval bot bilan shaxsiy chatda ro'yxatdan o'ting.",
        "ru": "{name}, чтобы начать батл, сначала зарегистрируйтесь в личном чате с ботом.",
        "en": "{name}, to start a battle, register in a private chat with the bot first.",
    },
    "battle_choose_theme": {
        "uz": "⚔️ {name}, bellashuv mavzusini tanlang:",
        "ru": "⚔️ {name}, выберите тему батла:",
        "en": "⚔️ {name}, choose a theme for the battle:",
    },
    "battle_already_active": {
        "uz": "Bu guruhda bellashuv allaqachon ketmoqda.",
        "ru": "В этой группе уже идёт батл.",
        "en": "A battle is already running in this group.",
    },
    "battle_lobby": {
        "uz": "⚔️ <b>Bellashuv</b> · {theme}\n{n} ta savol · har biriga {s} soniya\nBoshlovchi: {name}\n\n"
              "<b>Ishtirokchilar ({k}):</b>\n{players}\n\n"
              "Qatnashish uchun «Qo'shilish»ni bosing. {name} «Boshlash»ni bosganda yoki 2 daqiqadan so'ng "
              "avtomatik boshlanadi (kamida {min} kishi).",
        "ru": "⚔️ <b>Батл</b> · {theme}\n{n} вопросов · по {s} секунд\nОрганизатор: {name}\n\n"
              "<b>Участники ({k}):</b>\n{players}\n\n"
              "Нажмите «Присоединиться», чтобы участвовать. Батл начнётся, когда {name} нажмёт «Начать», или "
              "автоматически через 2 минуты (минимум {min} участника).",
        "en": "⚔️ <b>Battle</b> · {theme}\n{n} questions · {s} s each\nStarted by {name}\n\n"
              "<b>Players ({k}):</b>\n{players}\n\n"
              "Tap Join to play. It starts when {name} taps Start, or automatically in 2 minutes "
              "(at least {min} players).",
    },
    "btn_join": {"uz": "➕ Qo'shilish", "ru": "➕ Присоединиться", "en": "➕ Join"},
    "btn_start": {"uz": "▶️ Boshlash", "ru": "▶️ Начать", "en": "▶️ Start"},
    "btn_cancel": {"uz": "✖️ Bekor qilish", "ru": "✖️ Отменить", "en": "✖️ Cancel"},
    "battle_started": {
        "uz": "⚔️ <b>Bellashuv boshlandi!</b> · {theme}\nIshtirokchilar: {players}\nOmad! 🍀",
        "ru": "⚔️ <b>Батл начался!</b> · {theme}\nУчастники: {players}\nУдачи! 🍀",
        "en": "⚔️ <b>Battle started!</b> · {theme}\nPlayers: {players}\nGood luck! 🍀",
    },
    "battle_question_header": {
        "uz": "⚔️ {theme} — savol {i}/{n} · ⏱ {s} soniya",
        "ru": "⚔️ {theme} — вопрос {i}/{n} · ⏱ {s} с",
        "en": "⚔️ {theme} — question {i}/{n} · ⏱ {s} s",
    },
    "battle_answered": {"uz": "Javob berdi: {a}/{p}", "ru": "Ответили: {a}/{p}", "en": "Answered: {a}/{p}"},
    "battle_correct_count": {
        "uz": "✅ To'g'ri javob berdi: {c}/{p}",
        "ru": "✅ Ответили верно: {c}/{p}",
        "en": "✅ Correct: {c}/{p}",
    },
    "battle_top": {"uz": "🏆 Hozircha:", "ru": "🏆 Сейчас:", "en": "🏆 So far:"},
    "battle_points": {"uz": "ball", "ru": "очк.", "en": "pts"},
    "battle_cancelled": {
        "uz": "✖️ Bellashuv bekor qilindi.",
        "ru": "✖️ Батл отменён.",
        "en": "✖️ Battle cancelled.",
    },
    "battle_cancelled_players": {
        "uz": "✖️ Bellashuv bekor qilindi: yetarli ishtirokchi qo'shilmadi (kamida {min}).",
        "ru": "✖️ Батл отменён: недостаточно участников (минимум {min}).",
        "en": "✖️ Battle cancelled: not enough players joined (at least {min}).",
    },
    "battle_results_title": {
        "uz": "🏁 <b>Bellashuv natijalari</b> — {theme}",
        "ru": "🏁 <b>Итоги батла</b> — {theme}",
        "en": "🏁 <b>Battle results</b> — {theme}",
    },
    "battle_results_footer": {
        "uz": "Har bir ishtirokchiga xatolar tahlili shaxsiy chatda yuborildi.",
        "ru": "Каждому участнику отправлен разбор ошибок в личном чате.",
        "en": "Each player got a mistakes review in a private chat.",
    },
    "battle_no_battle": {
        "uz": "Hozir faol bellashuv yo'q.",
        "ru": "Сейчас нет активного батла.",
        "en": "There's no active battle right now.",
    },
    "battle_dm_title": {
        "uz": "⚔️ <b>Bellashuv tahlili</b> — {theme}\nO'rin: <b>{rank}/{total}</b> · {points} ball · "
              "to'g'ri: {c}/{n}",
        "ru": "⚔️ <b>Разбор батла</b> — {theme}\nМесто: <b>{rank}/{total}</b> · {points} очк. · "
              "верно: {c}/{n}",
        "en": "⚔️ <b>Battle review</b> — {theme}\nRank: <b>{rank}/{total}</b> · {points} pts · "
              "correct: {c}/{n}",
    },
    "battle_dm_registered": {
        "uz": "✅ Tayyor! Guruhga qayting va «➕ Qo'shilish» tugmasini bosing.",
        "ru": "✅ Готово! Вернитесь в группу и нажмите «➕ Присоединиться».",
        "en": "✅ All set! Go back to the group and tap ➕ Join.",
    },
    "grp_language_admin_only": {
        "uz": "Guruh tilini faqat adminlar o'zgartira oladi.",
        "ru": "Язык группы могут менять только админы.",
        "en": "Only group admins can change the group language.",
    },
    "grp_language_set": {
        "uz": "Guruh tili: {name}",
        "ru": "Язык группы: {name}",
        "en": "Group language: {name}",
    },
    # popups (player's own language)
    "toast_joined": {"uz": "Siz qo'shildingiz! ✅", "ru": "Вы в игре! ✅", "en": "You're in! ✅"},
    "toast_already_joined": {"uz": "Siz allaqachon qo'shilgansiz.", "ru": "Вы уже участвуете.",
                             "en": "You've already joined."},
    "toast_need_players": {"uz": "Kamida {min} ishtirokchi kerak.", "ru": "Нужно минимум {min} участника.",
                           "en": "At least {min} players are needed."},
    "toast_not_lobby": {"uz": "Bu bellashuvga qo'shilish yopilgan.", "ru": "Набор в этот батл закрыт.",
                        "en": "This battle is no longer open."},
    "toast_not_allowed": {"uz": "Buni faqat boshlovchi yoki admin qila oladi.",
                          "ru": "Это может сделать только организатор или админ.",
                          "en": "Only the starter or a group admin can do this."},
    "toast_only_starter": {"uz": "Buni faqat bellashuvni boshlagan kishi qila oladi.",
                           "ru": "Это может сделать только тот, кто начал батл.",
                           "en": "Only the person who started the battle can do this."},
    "toast_not_player": {"uz": "Siz bu bellashuvda qatnashmayapsiz. Keyingisiga qo'shiling!",
                         "ru": "Вы не участвуете в этом батле. Присоединяйтесь к следующему!",
                         "en": "You're not in this battle. Join the next one!"},
    "toast_answer_saved": {"uz": "Javobingiz qabul qilindi: {letter}", "ru": "Ответ принят: {letter}",
                           "en": "Answer saved: {letter}"},
    "toast_already_answered": {"uz": "Siz allaqachon javob bergansiz.", "ru": "Вы уже ответили.",
                               "en": "You've already answered."},
    "toast_too_late": {"uz": "Bu savol uchun vaqt tugadi.", "ru": "Время на этот вопрос вышло.",
                       "en": "Time's up for this question."},
    "toast_battle_active": {"uz": "Bu guruhda bellashuv allaqachon ketmoqda.", "ru": "В группе уже идёт батл.",
                            "en": "A battle is already running here."},
})

# ---- practice: random or in order (by question number)
TEXTS.update({
    "choose_order": {
        "uz": "Savollar qanday tartibda berilsin?",
        "ru": "В каком порядке задавать вопросы?",
        "en": "In which order should the questions come?",
    },
    "order_random": {"uz": "🎲 Tasodifiy", "ru": "🎲 Случайно", "en": "🎲 Random"},
    "order_in_order": {"uz": "🔢 Tartib bo'yicha", "ru": "🔢 По порядку", "en": "🔢 In order"},
    "choose_start": {
        "uz": "Nechanchi savoldan boshlaysiz? Tugmani bosing yoki 1 dan {max} gacha son yuboring.",
        "ru": "С какого вопроса начать? Нажмите кнопку или отправьте число от 1 до {max}.",
        "en": "Start from which question? Tap a button or send a number from 1 to {max}.",
    },
    "choose_count_from": {
        "uz": "#{start} dan boshlab nechta savol? Tugmani bosing yoki 1 dan {max} gacha son yuboring.",
        "ru": "Сколько вопросов, начиная с №{start}? Нажмите кнопку или отправьте число от 1 до {max}.",
        "en": "How many questions from #{start}? Tap a button or send a number from 1 to {max}.",
    },
    "all_remaining": {"uz": "Qolgan hammasi ({n})", "ru": "Все оставшиеся ({n})", "en": "All remaining ({n})"},
    "next_chunk": {"uz": "➡️ Keyingi {n} ta", "ru": "➡️ Следующие {n}", "en": "➡️ Next {n}"},
    "web_start_from": {"uz": "Nechanchi savoldan", "ru": "С вопроса №", "en": "Start from #"},
    "web_choose_count_from": {
        "uz": "#{start} dan boshlab nechta savol? (1–{max})",
        "ru": "Сколько вопросов, начиная с №{start}? (1–{max})",
        "en": "How many questions from #{start}? (1–{max})",
    },
})

# ---- user tests: upload, manage, share (see bot/mytests.py)
TEXTS.update({
    "btn_add_test": {"uz": "➕ Test qo'shish", "ru": "➕ Добавить тест", "en": "➕ Add a test"},
    "btn_template": {"uz": "📄 Shablon", "ru": "📄 Шаблон", "en": "📄 Template"},
    "add_test_prompt": {
        "uz": "📥 Test faylini shu yerga yuboring: <b>Word (.docx)</b> yoki <b>matn (.txt)</b>, 2 MB gacha, "
              "{min}–{max} ta savol.\n\nFormatni ko'rish uchun «📄 Shablon» tugmasini bosing.",
        "ru": "📥 Отправьте сюда файл теста: <b>Word (.docx)</b> или <b>текст (.txt)</b>, до 2 МБ, "
              "{min}–{max} вопросов.\n\nЧтобы увидеть формат, нажмите «📄 Шаблон».",
        "en": "📥 Send the test file here: <b>Word (.docx)</b> or <b>text (.txt)</b>, up to 2 MB, "
              "{min}–{max} questions.\n\nTap «📄 Template» to see the format.",
    },
    "template_docx_caption": {
        "uz": "📄 <b>Word shabloni.</b> Jadvalning har bir qatori - bitta savol: 1-ustun savol, 2-ustun "
              "<b>to'g'ri</b> javob, keyingilari noto'g'ri javoblar (jami 2–6 ta javob). Sarlavha qatori qo'shmang.",
        "ru": "📄 <b>Шаблон Word.</b> Каждая строка таблицы - один вопрос: столбец 1 вопрос, столбец 2 "
              "<b>правильный</b> ответ, дальше неправильные (всего 2–6 ответов). Строку заголовков не добавляйте.",
        "en": "📄 <b>Word template.</b> Each table row is one question: column 1 the question, column 2 the "
              "<b>correct</b> answer, then wrong answers (2–6 answers in total). Don't add a header row.",
    },
    "template_txt_caption": {
        "uz": "📄 <b>Matn shabloni (.txt).</b> <code>?</code> bilan savol, <code>+</code> bilan to'g'ri javob "
              "(bitta), <code>-</code> bilan noto'g'ri javoblar boshlanadi. Savollar orasida bo'sh qator. "
              "Faylni UTF-8 kodlashda saqlang.",
        "ru": "📄 <b>Текстовый шаблон (.txt).</b> <code>?</code> - вопрос, <code>+</code> - правильный ответ "
              "(один), <code>-</code> - неправильные ответы. Между вопросами пустая строка. "
              "Сохраняйте файл в кодировке UTF-8.",
        "en": "📄 <b>Text template (.txt).</b> <code>?</code> starts a question, <code>+</code> the correct "
              "answer (exactly one), <code>-</code> each wrong answer. A blank line between questions. "
              "Save the file as UTF-8.",
    },
    "upload_checking": {"uz": "⏳ Fayl tekshirilmoqda…", "ru": "⏳ Проверяю файл…", "en": "⏳ Checking the file…"},
    "upload_errors": {
        "uz": "❌ Faylda xatolar bor, hech narsa saqlanmadi. Tuzatib, qayta yuboring:",
        "ru": "❌ В файле есть ошибки, ничего не сохранено. Исправьте и отправьте снова:",
        "en": "❌ The file has errors, nothing was saved. Fix them and send it again:",
    },
    "upload_more_errors": {"uz": "…va yana {n} ta xato.", "ru": "…и ещё {n} ошиб.", "en": "…and {n} more."},
    "ask_test_name": {
        "uz": "✅ <b>{n} ta savol</b> topildi.\n\nTest nomi: <b>{name}</b>?\nTugmani bosing yoki boshqa nom "
              "yozib yuboring.",
        "ru": "✅ Найдено <b>{n} вопросов</b>.\n\nНазвание теста: <b>{name}</b>?\nНажмите кнопку или "
              "отправьте другое название.",
        "en": "✅ Found <b>{n} questions</b>.\n\nTest name: <b>{name}</b>?\nTap the button or send another "
              "name.",
    },
    "btn_use_name": {"uz": "✅ «{name}»", "ru": "✅ «{name}»", "en": "✅ «{name}»"},
    "ask_scope": {
        "uz": "Bu test kimlar uchun?", "ru": "Для кого этот тест?", "en": "Who is this test for?",
    },
    "btn_scope_global": {"uz": "🌍 Global (hamma)", "ru": "🌍 Глобальный (все)", "en": "🌍 Global (everyone)"},
    "btn_scope_personal": {"uz": "👤 Shaxsiy", "ru": "👤 Личный", "en": "👤 Personal"},
    "test_saved": {
        "uz": "✅ «{name}» saqlandi ({n} ta savol).",
        "ru": "✅ «{name}» сохранён ({n} вопросов).",
        "en": "✅ «{name}» saved ({n} questions).",
    },
    "replace_prompt": {
        "uz": "🔄 «{name}» uchun yangi faylni yuboring (.docx yoki .txt).",
        "ru": "🔄 Отправьте новый файл для «{name}» (.docx или .txt).",
        "en": "🔄 Send the new file for «{name}» (.docx or .txt).",
    },
    "replace_confirm": {
        "uz": "«{name}»: hozir {old} ta savol, yangi faylda {new} ta. Almashtirilsinmi? Natijalar saqlanib qoladi.",
        "ru": "«{name}»: сейчас {old} вопросов, в новом файле {new}. Заменить? Результаты сохранятся.",
        "en": "«{name}»: {old} questions now, {new} in the new file. Replace? Past results are kept.",
    },
    "btn_replace_yes": {"uz": "✅ Almashtirish", "ru": "✅ Заменить", "en": "✅ Replace"},
    "test_replaced": {
        "uz": "✅ «{name}» yangilandi: +{added} yangi, {updated} o'zgargan, {removed} olib tashlangan.",
        "ru": "✅ «{name}» обновлён: +{added} новых, {updated} изменено, {removed} убрано.",
        "en": "✅ «{name}» updated: +{added} new, {updated} changed, {removed} removed.",
    },
    "rename_prompt": {
        "uz": "✏️ «{name}» uchun yangi nom yozing:",
        "ru": "✏️ Отправьте новое название для «{name}»:",
        "en": "✏️ Send a new name for «{name}»:",
    },
    "renamed": {"uz": "✅ Yangi nom: «{name}»", "ru": "✅ Новое название: «{name}»", "en": "✅ New name: «{name}»"},
    "delete_confirm": {
        "uz": "🗑 «{name}» o'chirilsinmi? U ulashilgan guruhlardan ham yo'qoladi. Natijalar tarixda qoladi.",
        "ru": "🗑 Удалить «{name}»? Он исчезнет и из групп, где им поделились. Результаты останутся в истории.",
        "en": "🗑 Delete «{name}»? It also disappears from groups it's shared with. Past results stay in history.",
    },
    "btn_delete_yes": {"uz": "🗑 Ha, o'chirish", "ru": "🗑 Да, удалить", "en": "🗑 Yes, delete"},
    "deleted": {"uz": "🗑 «{name}» o'chirildi.", "ru": "🗑 «{name}» удалён.", "en": "🗑 «{name}» deleted."},
    "kind_global": {"uz": "🌍 Global test", "ru": "🌍 Глобальный тест", "en": "🌍 Global test"},
    "kind_mine": {"uz": "👤 Sizning testingiz", "ru": "👤 Ваш тест", "en": "👤 Your test"},
    "kind_group": {"uz": "👥 Guruhdan ulashilgan test", "ru": "👥 Тест из группы", "en": "👥 Shared from a group"},
    "shared_with": {"uz": "Ulashilgan: {groups}", "ru": "Доступен в группах: {groups}", "en": "Shared with: {groups}"},
    "btn_rename": {"uz": "✏️ Nomi", "ru": "✏️ Название", "en": "✏️ Rename"},
    "btn_replace": {"uz": "🔄 Faylni almashtirish", "ru": "🔄 Заменить файл", "en": "🔄 Replace file"},
    "btn_share_group": {"uz": "📤 Guruhga ulashish", "ru": "📤 Поделиться с группой", "en": "📤 Share to a group"},
    "btn_shares": {"uz": "👥 Ulashilgan guruhlar", "ru": "👥 Где доступен", "en": "👥 Shares"},
    "btn_delete": {"uz": "🗑 O'chirish", "ru": "🗑 Удалить", "en": "🗑 Delete"},
    "btn_make_global": {"uz": "🌍 Global qilish", "ru": "🌍 Сделать глобальным", "en": "🌍 Make global"},
    "btn_make_personal": {"uz": "👤 Shaxsiy qilish", "ru": "👤 Сделать личным", "en": "👤 Make personal"},
    "shares_list": {
        "uz": "👥 «{name}» quyidagi guruhlarga ulashilgan. Olib tashlash uchun guruhni bosing:",
        "ru": "👥 «{name}» доступен в этих группах. Нажмите на группу, чтобы убрать:",
        "en": "👥 «{name}» is shared with these groups. Tap a group to unshare:",
    },
    "shares_none": {
        "uz": "👥 «{name}» hali hech qaysi guruhga ulashilmagan.",
        "ru": "👥 «{name}» пока ни с одной группой не делились.",
        "en": "👥 «{name}» isn't shared with any group yet.",
    },
    "made_global": {"uz": "🌍 «{name}» endi global test.", "ru": "🌍 «{name}» теперь глобальный.",
                    "en": "🌍 «{name}» is now a global test."},
    "made_personal": {"uz": "👤 «{name}» endi shaxsiy test.", "ru": "👤 «{name}» теперь личный.",
                      "en": "👤 «{name}» is now a personal test."},
    "err_name_taken": {
        "uz": "Bunday nomli test allaqachon bor. Boshqa nom yozing:",
        "ru": "Тест с таким названием уже есть. Отправьте другое название:",
        "en": "A test with this name already exists. Send another name:",
    },
    "err_bad_name": {
        "uz": "Nom 1–100 belgidan iborat bo'lishi kerak. Qayta yozing:",
        "ru": "Название должно быть от 1 до 100 символов. Отправьте ещё раз:",
        "en": "The name must be 1–100 characters. Send it again:",
    },
    "err_too_many_tests": {
        "uz": "Sizda allaqachon {max} ta test bor. Yangisini qo'shish uchun birortasini o'chiring.",
        "ru": "У вас уже {max} тестов. Удалите один, чтобы добавить новый.",
        "en": "You already have {max} tests. Delete one to add a new one.",
    },
    "err_test_gone": {
        "uz": "Bu test topilmadi yoki o'chirilgan.",
        "ru": "Тест не найден или удалён.",
        "en": "This test doesn't exist or was deleted.",
    },
    "err_upload_expired": {
        "uz": "Fayl ma'lumotlari eskirdi. Faylni qayta yuboring.",
        "ru": "Данные файла устарели. Отправьте файл ещё раз.",
        "en": "That upload expired. Please send the file again.",
    },
    "my_id": {"uz": "Sizning Telegram ID: <code>{id}</code>", "ru": "Ваш Telegram ID: <code>{id}</code>",
              "en": "Your Telegram ID: <code>{id}</code>"},
    # where a file error was found
    "where_row": {"uz": "{n}-qator", "ru": "Строка таблицы {n}", "en": "Row {n}"},
    "where_line": {"uz": "{n}-satr", "ru": "Строка {n}", "en": "Line {n}"},
    # file errors (codes from bot/testfile.py)
    "fileerr_no_correct": {"uz": "to'g'ri javob yo'q", "ru": "нет правильного ответа",
                           "en": "no correct answer"},
    "fileerr_too_few_options": {"uz": "2 tadan kam javob", "ru": "меньше 2 ответов",
                                "en": "fewer than 2 answers"},
    "fileerr_duplicate_question": {"uz": "takroriy savol", "ru": "повторяющийся вопрос",
                                   "en": "duplicate question"},
    "fileerr_duplicate_options": {"uz": "ikkita javob bir xil", "ru": "два одинаковых ответа",
                                  "en": "two answers are the same"},
    "fileerr_several_correct": {"uz": "bittadan ortiq to'g'ri javob (+)", "ru": "больше одного правильного ответа (+)",
                                "en": "more than one correct answer (+)"},
    "fileerr_empty_question": {"uz": "savol matni bo'sh", "ru": "пустой вопрос", "en": "empty question"},
    "fileerr_empty_option": {"uz": "javob matni bo'sh", "ru": "пустой ответ", "en": "empty answer"},
    "fileerr_text_before_question": {
        "uz": "birinchi savoldan oldin matn bor (savol «?» bilan boshlanishi kerak)",
        "ru": "текст перед первым вопросом (вопрос должен начинаться с «?»)",
        "en": "text before the first question (a question must start with «?»)",
    },
    "fileerr_no_table": {"uz": "faylda jadval yo'q", "ru": "в файле нет таблицы", "en": "the file has no table"},
    "fileerr_no_questions": {"uz": "savollar topilmadi", "ru": "вопросы не найдены", "en": "no questions found"},
    "fileerr_too_few_questions": {"uz": "faqat {n} ta savol (kamida {min} ta kerak)",
                                  "ru": "только {n} вопросов (нужно минимум {min})",
                                  "en": "only {n} questions (at least {min} needed)"},
    "fileerr_too_many_questions": {"uz": "{n} ta savol (ko'pi bilan {max} ta)",
                                   "ru": "{n} вопросов (максимум {max})",
                                   "en": "{n} questions (at most {max})"},
    "fileerr_too_many_options": {"uz": "javoblar juda ko'p (ko'pi bilan {max} ta)",
                                 "ru": "слишком много ответов (максимум {max})",
                                 "en": "too many answers (at most {max})"},
    "fileerr_question_too_long": {"uz": "savol juda uzun (ko'pi bilan {max} belgi)",
                                  "ru": "вопрос слишком длинный (максимум {max} символов)",
                                  "en": "question too long (at most {max} characters)"},
    "fileerr_option_too_long": {"uz": "javob juda uzun (ko'pi bilan {max} belgi)",
                                "ru": "ответ слишком длинный (максимум {max} символов)",
                                "en": "answer too long (at most {max} characters)"},
    "fileerr_unsupported_type": {"uz": "faqat .docx yoki .txt fayl qabul qilinadi",
                                 "ru": "принимаются только файлы .docx или .txt",
                                 "en": "only .docx or .txt files are accepted"},
    "fileerr_file_too_big": {"uz": "fayl juda katta (ko'pi bilan {max_mb} MB)",
                             "ru": "файл слишком большой (максимум {max_mb} МБ)",
                             "en": "file too big (at most {max_mb} MB)"},
    "fileerr_unreadable": {"uz": "faylni o'qib bo'lmadi (buzilgan yoki haqiqiy .docx emas)",
                           "ru": "файл не читается (повреждён или это не настоящий .docx)",
                           "en": "the file can't be read (damaged, or not a real .docx)"},
    # groups
    "grp_addtest_choose": {
        "uz": "{name}, bu guruhga qaysi testingizni ulashasiz?",
        "ru": "{name}, каким тестом поделиться с этой группой?",
        "en": "{name}, which of your tests should this group get?",
    },
    "grp_addtest_none": {
        "uz": "{name}, sizda hali shaxsiy test yo'q. Bot bilan shaxsiy chatda «➕ Test qo'shish» orqali yarating.",
        "ru": "{name}, у вас пока нет своих тестов. Создайте тест в личном чате с ботом: «➕ Добавить тест».",
        "en": "{name}, you have no tests of your own yet. Create one in a private chat with the bot: «➕ Add a test».",
    },
    "grp_shared": {
        "uz": "✅ «{test}» endi bu guruhda: bellashuvlarda va a'zolarning shaxsiy mashqlarida foydalanish mumkin.",
        "ru": "✅ «{test}» теперь доступен в этой группе: для батлов и личной практики участников.",
        "en": "✅ «{test}» is now available in this group: for battles and members' own practice.",
    },
    "grp_already_shared": {
        "uz": "«{test}» bu guruhga allaqachon ulashilgan.",
        "ru": "«{test}» уже доступен в этой группе.",
        "en": "«{test}» is already shared with this group.",
    },
    "grp_removetest_choose": {
        "uz": "Qaysi testni bu guruhdan olib tashlaysiz?",
        "ru": "Какой тест убрать из этой группы?",
        "en": "Which test should be removed from this group?",
    },
    "grp_removetest_none": {
        "uz": "Bu guruhga hech qanday shaxsiy test ulashilmagan.",
        "ru": "С этой группой не делились личными тестами.",
        "en": "No personal tests are shared with this group.",
    },
    "grp_unshared": {
        "uz": "«{test}» bu guruhdan olib tashlandi.",
        "ru": "«{test}» убран из этой группы.",
        "en": "«{test}» was removed from this group.",
    },
    "toast_not_owner_or_admin": {
        "uz": "Buni faqat test muallifi yoki guruh admini qila oladi.",
        "ru": "Это может сделать только автор теста или админ группы.",
        "en": "Only the test's owner or a group admin can do this.",
    },
    "toast_only_owner": {
        "uz": "Buni faqat test muallifi qila oladi.",
        "ru": "Это может сделать только автор теста.",
        "en": "Only the test's owner can do this.",
    },
})

GROUP_COMMAND_DESCRIPTIONS_EXTRA = {
    "addtest": {"uz": "Testimni ulashish", "ru": "Поделиться тестом", "en": "Share my test"},
    "removetest": {"uz": "Testni olib tashlash", "ru": "Убрать тест", "en": "Remove a test"},
}
COMMAND_DESCRIPTIONS_EXTRA = {
    "template": {"uz": "Test shabloni", "ru": "Шаблон теста", "en": "Test template"},
}

GROUP_COMMAND_DESCRIPTIONS = {
    "battle": {"uz": "Bellashuv boshlash", "ru": "Начать батл", "en": "Start a battle"},
    "battle_stop": {"uz": "Bellashuvni bekor qilish", "ru": "Отменить батл", "en": "Cancel the battle"},
    "language": {"uz": "Guruh tili", "ru": "Язык группы", "en": "Group language"},
    "help": {"uz": "Yordam", "ru": "Помощь", "en": "Help"},
    **GROUP_COMMAND_DESCRIPTIONS_EXTRA,
}

COMMAND_DESCRIPTIONS = {
    "start": {"uz": "Bosh menyu", "ru": "Главное меню", "en": "Main menu"},
    "top": {"uz": "Top natijalar", "ru": "Лучшие результаты", "en": "Top results"},
    "profile": {"uz": "Profil", "ru": "Профиль", "en": "Profile"},
    "logout": {"uz": "Tizimdan chiqish", "ru": "Выйти", "en": "Log out"},
    "stop": {"uz": "Testni to'xtatish", "ru": "Остановить тест", "en": "Stop the test"},
    "results": {"uz": "Natijalarim", "ru": "Мои результаты", "en": "My results"},
    "language": {"uz": "Tilni o'zgartirish", "ru": "Сменить язык", "en": "Change language"},
    "help": {"uz": "Yordam", "ru": "Помощь", "en": "Help"},
    **COMMAND_DESCRIPTIONS_EXTRA,
}


def normalize_language(code: str | None) -> str:
    code = (code or "").split("-")[0].lower()
    return code if code in LANGUAGES else DEFAULT_LANGUAGE


def t(lang: str | None, key: str, **kwargs) -> str:
    entry = TEXTS[key]
    text = entry.get(lang or DEFAULT_LANGUAGE) or entry[DEFAULT_LANGUAGE]
    return text.format(**kwargs) if kwargs else text


def all_texts(lang: str | None) -> dict[str, str]:
    """Every interface text in one language (raw templates), for the Mini App frontend."""
    lang = normalize_language(lang)
    return {key: entry.get(lang) or entry[DEFAULT_LANGUAGE] for key, entry in TEXTS.items()}
