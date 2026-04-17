import logging
import os
import json
import random
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[logging.FileHandler("bot.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8728403550:AAEuSnXPlqf26AotyOttevgc0sGpAFYGmMA"
ADMIN_ID  = 0  # <-- Öz Telegram ID-ňi ýaz (https://t.me/userinfobot)
DATA_FILE = "data.json"

# ── Dil tekstleri ─────────────────────────────────────────────────────────────
TEXTS = {
    "tk": {
        "welcome"       : "Salam {name}! Hoş geldiňiz! 🥰",
        "menu"          : "📋 Baş menýu:",
        "balance"       : "💰 Balans: {bal} TMT",
        "daily_done"    : "🎁 Günlük bonus: +0.03 TMT alyndy!",
        "daily_already" : "⏰ Günlük bonusy eýýäm aldyňyz!",
        "premium_only"  : "💎 Diňe Premium ulanyjylar üçin!\n\n/premium ýaz.",
        "no_balance"    : "💰 Ýeterlik balans ýok!",
        "withdraw_low"  : "⚠️ Pul çekmek üçin 5 TMT gerek!\nBalansiňiz: {bal} TMT",
        "withdraw_no_premium": "💎 Pul çekmek üçin Premium gerek!\n\n/premium ýaz.",
        "withdraw_info" : "✅ Pul çekmek üçin @Google_alsat bilen habarlaş!\nBalansiňiz: {bal} TMT",
        "ad_added"      : "✅ Ilan goşuldy! +{earn} TMT gazandyňyz.",
        "ad_limit"      : "⚠️ Ilan limitiňiz doldy!",
        "lang_changed"  : "✅ Dil üýtgedildi: Türkmençe",
        "invite_link"   : "🔗 Çakylyk salgyňyz:\n{link}\n\n👥 Çagyrylanlar: {count}",
        "profile"       : (
            "👤 Profil\n\n"
            "🆔 ID: {uid}\n"
            "👤 At: {name}\n"
            "💰 Balans: {bal} TMT\n"
            "💎 Premium: {prem}\n"
            "📢 Çagyrylanlar: {inv}\n"
            "📝 Ilanlar: {ads}\n"
            "❤️ Begeniler: {likes}"
        ),
    },
    "tr": {
        "welcome"       : "Merhaba {name}! Hoş geldiniz! 🥰",
        "menu"          : "📋 Ana menü:",
        "balance"       : "💰 Bakiye: {bal} TMT",
        "daily_done"    : "🎁 Günlük bonus: +0.03 TMT alındı!",
        "daily_already" : "⏰ Günlük bonusu zaten aldınız!",
        "premium_only"  : "💎 Sadece Premium kullanıcılar için!\n\n/premium yaz.",
        "no_balance"    : "💰 Yeterli bakiye yok!",
        "withdraw_low"  : "⚠️ Para çekmek için 5 TMT gerekli!\nBakiyeniz: {bal} TMT",
        "withdraw_no_premium": "💎 Para çekmek için Premium gerekli!\n\n/premium yaz.",
        "withdraw_info" : "✅ Para çekmek için @Google_alsat ile iletişime geç!\nBakiyeniz: {bal} TMT",
        "ad_added"      : "✅ İlan eklendi! +{earn} TMT kazandınız.",
        "ad_limit"      : "⚠️ İlan limitiniz doldu!",
        "lang_changed"  : "✅ Dil değiştirildi: Türkçe",
        "invite_link"   : "🔗 Davet linkiniz:\n{link}\n\n👥 Davet edilenler: {count}",
        "profile"       : (
            "👤 Profil\n\n"
            "🆔 ID: {uid}\n"
            "👤 İsim: {name}\n"
            "💰 Bakiye: {bal} TMT\n"
            "💎 Premium: {prem}\n"
            "📢 Davet edilenler: {inv}\n"
            "📝 İlanlar: {ads}\n"
            "❤️ Beğeniler: {likes}"
        ),
    },
    "ru": {
        "welcome"       : "Привет {name}! Добро пожаловать! 🥰",
        "menu"          : "📋 Главное меню:",
        "balance"       : "💰 Баланс: {bal} TMT",
        "daily_done"    : "🎁 Ежедневный бонус: +0.03 TMT получен!",
        "daily_already" : "⏰ Вы уже получили ежедневный бонус!",
        "premium_only"  : "💎 Только для Premium пользователей!\n\nНапишите /premium.",
        "no_balance"    : "💰 Недостаточно средств!",
        "withdraw_low"  : "⚠️ Для вывода нужно 5 TMT!\nВаш баланс: {bal} TMT",
        "withdraw_no_premium": "💎 Для вывода нужен Premium!\n\nНапишите /premium.",
        "withdraw_info" : "✅ Для вывода свяжитесь с @Google_alsat!\nВаш баланс: {bal} TMT",
        "ad_added"      : "✅ Объявление добавлено! +{earn} TMT заработано.",
        "ad_limit"      : "⚠️ Лимит объявлений исчерпан!",
        "lang_changed"  : "✅ Язык изменён: Русский",
        "invite_link"   : "🔗 Ваша реферальная ссылка:\n{link}\n\n👥 Приглашённых: {count}",
        "profile"       : (
            "👤 Профиль\n\n"
            "🆔 ID: {uid}\n"
            "👤 Имя: {name}\n"
            "💰 Баланс: {bal} TMT\n"
            "💎 Premium: {prem}\n"
            "📢 Приглашённых: {inv}\n"
            "📝 Объявлений: {ads}\n"
            "❤️ Лайков: {likes}"
        ),
    },
}

CATEGORIES = ["📱 Elektronika", "🚗 Maşyn", "🏠 Öý", "👗 Köneleme", "📦 Başga"]

# ── Conversation states ───────────────────────────────────────────────────────
(
    AD_CATEGORY, AD_TITLE, AD_DESC, AD_PRICE, AD_PHOTO,
    BROWSE_CAT, BROWSE_LIST,
    LIKE_WAIT,
) = range(8)

# ── Veritabanı (JSON) ─────────────────────────────────────────────────────────
def load() -> dict:
    if not os.path.exists(DATA_FILE):
        return {"users": {}, "ads": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save(db: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def get_user(db: dict, uid: int, name: str = "") -> dict:
    key = str(uid)
    if key not in db["users"]:
        db["users"][key] = {
            "id"          : uid,
            "name"        : name,
            "lang"        : "tr",
            "balance"     : 0.0,
            "premium_until": None,
            "last_daily"  : None,
            "invites"     : 0,
            "invited_by"  : None,
            "ads_count"   : 0,
            "ads_this_year": 0,
            "year_reset"  : str(datetime.now().year),
            "likes_given" : [],       # [{"ad_id":..,"time":...}]
            "likes_received": 0,
            "total_withdrawn": 0.0,
        }
    return db["users"][key]

def t(user: dict, key: str, **kw) -> str:
    lang = user.get("lang", "tr")
    return TEXTS[lang][key].format(**kw)

def is_premium(user: dict) -> bool:
    if user.get("premium_until") == "unlimited":
        return True
    if user.get("premium_until"):
        return datetime.fromisoformat(user["premium_until"]) > datetime.now()
    return False

def premium_str(user: dict) -> str:
    if not is_premium(user):
        return "❌"
    if user.get("premium_until") == "unlimited":
        return "♾️ Sınırsız"
    until = datetime.fromisoformat(user["premium_until"])
    return f"✅ {until.strftime('%d.%m.%Y')}"

def add_premium(user: dict, days: int) -> None:
    if user.get("premium_until") == "unlimited":
        return
    now = datetime.now()
    if user.get("premium_until"):
        base = max(datetime.fromisoformat(user["premium_until"]), now)
    else:
        base = now
    user["premium_until"] = (base + timedelta(days=days)).isoformat()

def next_ad_id(db: dict) -> int:
    return max((a["id"] for a in db["ads"]), default=0) + 1

# ── Klaviatura ────────────────────────────────────────────────────────────────
def main_menu(lang: str) -> InlineKeyboardMarkup:
    if lang == "tk":
        rows = [
            [InlineKeyboardButton("📝 Ilan goş",        callback_data="add_ad"),
             InlineKeyboardButton("🔍 Ilanlary gör",    callback_data="browse")],
            [InlineKeyboardButton("📋 Ilanlarym",       callback_data="my_ads"),
             InlineKeyboardButton("👤 Profil",          callback_data="profile")],
            [InlineKeyboardButton("💰 Günlük bonus",    callback_data="daily"),
             InlineKeyboardButton("💳 Pul çek",         callback_data="withdraw")],
            [InlineKeyboardButton("🔗 Çakylyk",         callback_data="invite"),
             InlineKeyboardButton("💎 Premium",         callback_data="premium")],
            [InlineKeyboardButton("🌐 Dil",             callback_data="lang")],
        ]
    elif lang == "ru":
        rows = [
            [InlineKeyboardButton("📝 Добавить",        callback_data="add_ad"),
             InlineKeyboardButton("🔍 Объявления",      callback_data="browse")],
            [InlineKeyboardButton("📋 Мои объявления",  callback_data="my_ads"),
             InlineKeyboardButton("👤 Профиль",         callback_data="profile")],
            [InlineKeyboardButton("💰 Бонус",           callback_data="daily"),
             InlineKeyboardButton("💳 Вывод",           callback_data="withdraw")],
            [InlineKeyboardButton("🔗 Реферал",         callback_data="invite"),
             InlineKeyboardButton("💎 Premium",         callback_data="premium")],
            [InlineKeyboardButton("🌐 Язык",            callback_data="lang")],
        ]
    else:
        rows = [
            [InlineKeyboardButton("📝 İlan ekle",       callback_data="add_ad"),
             InlineKeyboardButton("🔍 İlanları gör",    callback_data="browse")],
            [InlineKeyboardButton("📋 İlanlarım",       callback_data="my_ads"),
             InlineKeyboardButton("👤 Profil",          callback_data="profile")],
            [InlineKeyboardButton("💰 Günlük bonus",    callback_data="daily"),
             InlineKeyboardButton("💳 Para çek",        callback_data="withdraw")],
            [InlineKeyboardButton("🔗 Davet",           callback_data="invite"),
             InlineKeyboardButton("💎 Premium",         callback_data="premium")],
            [InlineKeyboardButton("🌐 Dil",             callback_data="lang")],
        ]
    return InlineKeyboardMarkup(rows)

# ── /start ────────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid  = update.effective_user.id
    name = update.effective_user.first_name or "?"
    db   = load()
    user = get_user(db, uid, name)
    user["name"] = name

    # Davet sistemi
    args = context.args
    if args and args[0].startswith("ref_"):
        ref_id = int(args[0].replace("ref_", ""))
        if ref_id != uid and not user.get("invited_by"):
            user["invited_by"] = ref_id
            ref_key = str(ref_id)
            if ref_key in db["users"]:
                ref_user = db["users"][ref_key]
                ref_user["invites"] = ref_user.get("invites", 0) + 1
                ref_user["balance"] = round(ref_user.get("balance", 0) + 0.01, 4)
                inv = ref_user["invites"]
                # Premium ver
                if inv == 30:
                    add_premium(ref_user, 3)
                elif inv == 60:
                    add_premium(ref_user, 7)
                elif inv >= 100000:
                    ref_user["premium_until"] = "unlimited"
                # Admin'e bildir
                if ADMIN_ID:
                    try:
                        await context.bot.send_message(
                            ADMIN_ID,
                            f"🔔 Yeni davet!\n{ref_user['name']} → {name}\nToplam: {inv}"
                        )
                    except Exception:
                        pass

    save(db)
    text = t(user, "welcome", name=name)
    kb   = main_menu(user["lang"])
    if update.message:
        await update.message.reply_text(text, reply_markup=kb)
    else:
        await update.callback_query.edit_message_text(text, reply_markup=kb)

# ── Profil ────────────────────────────────────────────────────────────────────
async def profile_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)
    ads  = [a for a in db["ads"] if a["owner_id"] == uid]
    text = t(user, "profile",
             uid=uid,
             name=user["name"],
             bal=round(user["balance"], 4),
             prem=premium_str(user),
             inv=user.get("invites", 0),
             ads=len(ads),
             likes=user.get("likes_received", 0))
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
    await q.edit_message_text(text, reply_markup=kb)

# ── Günlük bonus ──────────────────────────────────────────────────────────────
async def daily_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)
    today = datetime.now().strftime("%Y-%m-%d")
    kb    = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
    if user.get("last_daily") == today:
        await q.edit_message_text(t(user, "daily_already"), reply_markup=kb)
        return
    user["last_daily"] = today
    user["balance"]    = round(user.get("balance", 0) + 0.03, 4)
    save(db)
    await q.edit_message_text(t(user, "daily_done"), reply_markup=kb)

# ── Para çekme ────────────────────────────────────────────────────────────────
async def withdraw_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)
    bal  = round(user.get("balance", 0), 4)
    kb   = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])

    if bal < 5:
        await q.edit_message_text(t(user, "withdraw_low", bal=bal), reply_markup=kb)
        return
    if not is_premium(user):
        await q.edit_message_text(t(user, "withdraw_no_premium"), reply_markup=kb)
        return
    # Admin'e bildir
    if ADMIN_ID:
        try:
            await context.bot.send_message(
                ADMIN_ID,
                f"💳 Para çekme talebi!\n👤 {user['name']} (@{update.effective_user.username})\n"
                f"🆔 {uid}\n💰 {bal} TMT"
            )
        except Exception:
            pass
    await q.edit_message_text(t(user, "withdraw_info", bal=bal), reply_markup=kb)

# ── Davet ─────────────────────────────────────────────────────────────────────
async def invite_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)
    bot_info = await context.bot.get_me()
    link  = f"https://t.me/{bot_info.username}?start=ref_{uid}"
    count = user.get("invites", 0)
    kb    = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
    await q.edit_message_text(t(user, "invite_link", link=link, count=count), reply_markup=kb)

# ── Premium ───────────────────────────────────────────────────────────────────
async def premium_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)
    if user.get("lang") == "tk":
        text = (
            "💎 *Premium*\n\n"
            "30 gün — 20 TMT\n\n"
            "Premium aýratynlyklary:\n"
            "✅ Günde 3 ilan\n"
            "✅ Ilan başına +0.30 TMT\n"
            "✅ Pul çekip bolýar (5 TMT-den)\n\n"
            "Satyn almak üçin: @Google_alsat\n\n"
            "Çakylyk arkaly mugt premium:\n"
            "👥 30 çakylyk = 3 gün\n"
            "👥 60 çakylyk = 7 gün\n"
            "👥 100 000 çakylyk = Çäksiz"
        )
    elif user.get("lang") == "ru":
        text = (
            "💎 *Premium*\n\n"
            "30 дней — 20 TMT\n\n"
            "Преимущества Premium:\n"
            "✅ 3 объявления в день\n"
            "✅ +0.30 TMT за объявление\n"
            "✅ Вывод средств (от 5 TMT)\n\n"
            "Для покупки: @Google_alsat\n\n"
            "Бесплатный Premium за рефералов:\n"
            "👥 30 рефералов = 3 дня\n"
            "👥 60 рефералов = 7 дней\n"
            "👥 100 000 рефералов = Безлимит"
        )
    else:
        text = (
            "💎 *Premium*\n\n"
            "30 gün — 20 TMT\n\n"
            "Premium özellikleri:\n"
            "✅ Günde 3 ilan\n"
            "✅ İlan başına +0.30 TMT\n"
            "✅ Para çekme (5 TMT'den)\n\n"
            "Satın almak için: @Google_alsat\n\n"
            "Davet ile ücretsiz premium:\n"
            "👥 30 davet = 3 gün\n"
            "👥 60 davet = 7 gün\n"
            "👥 100 000 davet = Sınırsız"
        )
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
    await q.edit_message_text(text, parse_mode="Markdown", reply_markup=kb)

# ── Dil seçimi ────────────────────────────────────────────────────────────────
async def lang_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q  = update.callback_query; await q.answer()
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇹🇲 Türkmençe", callback_data="setlang_tk"),
         InlineKeyboardButton("🇹🇷 Türkçe",    callback_data="setlang_tr"),
         InlineKeyboardButton("🇷🇺 Русский",   callback_data="setlang_ru")],
        [InlineKeyboardButton("🏠 Menü", callback_data="home")],
    ])
    await q.edit_message_text("🌐 Dil saýlaň / Dil seçin / Выберите язык:", reply_markup=kb)

async def setlang_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    lang = q.data.replace("setlang_", "")
    db   = load()
    user = get_user(db, uid)
    user["lang"] = lang
    save(db)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
    await q.edit_message_text(t(user, "lang_changed"), reply_markup=kb)

# ── İlan ekleme ───────────────────────────────────────────────────────────────
async def add_ad_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    q    = update.callback_query; await q.answer()
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)

    # Limit kontrolü
    year = str(datetime.now().year)
    if user.get("year_reset") != year:
        user["ads_this_year"] = 0
        user["year_reset"]    = year

    if is_premium(user):
        today = datetime.now().strftime("%Y-%m-%d")
        ads_today = sum(1 for a in db["ads"]
                        if a["owner_id"] == uid and a.get("date","").startswith(today))
        if ads_today >= 3:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
            await q.edit_message_text(t(user, "ad_limit"), reply_markup=kb)
            save(db); return ConversationHandler.END
    else:
        if user.get("ads_this_year", 0) >= 3:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
            await q.edit_message_text(t(user, "ad_limit"), reply_markup=kb)
            save(db); return ConversationHandler.END

    save(db)
    rows = [[InlineKeyboardButton(c, callback_data=f"adcat_{i}")] for i, c in enumerate(CATEGORIES)]
    rows.append([InlineKeyboardButton("❌ İptal", callback_data="home")])
    await q.edit_message_text("📂 Kategori seç:", reply_markup=InlineKeyboardMarkup(rows))
    return AD_CATEGORY

async def ad_set_cat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    q   = update.callback_query; await q.answer()
    idx = int(q.data.replace("adcat_", ""))
    context.user_data["ad_cat"] = CATEGORIES[idx]
    await q.edit_message_text("📝 Başlık yaz:")
    return AD_TITLE

async def ad_get_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["ad_title"] = update.message.text
    await update.message.reply_text("📄 Açıklama yaz:")
    return AD_DESC

async def ad_get_desc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["ad_desc"] = update.message.text
    await update.message.reply_text("💰 Fiyat yaz (örn: 50 TMT):")
    return AD_PRICE

async def ad_get_price(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["ad_price"] = update.message.text
    await update.message.reply_text("📸 Surat iber (ýok bolsa /skip ýaz):")
    return AD_PHOTO

async def ad_get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if update.message.photo:
        context.user_data["ad_photo"] = update.message.photo[-1].file_id
    else:
        context.user_data["ad_photo"] = None
    return await _save_ad(update, context)

async def ad_skip_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["ad_photo"] = None
    return await _save_ad(update, context)

async def _save_ad(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    uid  = update.effective_user.id
    db   = load()
    user = get_user(db, uid)
    earn = 0.30 if is_premium(user) else 0.02

    ad = {
        "id"        : next_ad_id(db),
        "owner_id"  : uid,
        "owner_name": user["name"],
        "owner_user": update.effective_user.username or str(uid),
        "category"  : context.user_data.get("ad_cat", "Başga"),
        "title"     : context.user_data.get("ad_title", ""),
        "desc"      : context.user_data.get("ad_desc", ""),
        "price"     : context.user_data.get("ad_price", ""),
        "photo"     : context.user_data.get("ad_photo"),
        "premium"   : is_premium(user),
        "likes"     : 0,
        "date"      : datetime.now().isoformat(),
    }
    db["ads"].append(ad)
    user["balance"]       = round(user.get("balance", 0) + earn, 4)
    user["ads_this_year"] = user.get("ads_this_year", 0) + 1
    save(db)
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
    msg = t(user, "ad_added", earn=earn)
    if update.message:
        await update.message.reply_text(msg, reply_markup=kb)
    return ConversationHandler.END

# ── İlan görüntüleme ──────────────────────────────────────────────────────────
async def browse_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    q  = update.callback_query; await q.answer()
    rows = [[InlineKeyboardButton(c, callback_data=f"bcat_{i}")] for i, c in enumerate(CATEGORIES)]
    rows.append([InlineKeyboardButton("🏠 Menü", callback_data="home")])
    await q.edit_message_text("📂 Kategori seç:", reply_markup=InlineKeyboardMarkup(rows))
    return BROWSE_CAT

async def browse_set_cat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    q   = update.callback_query; await q.answer()
    idx = int(q.data.replace("bcat_", ""))
    db  = load()
    ads = [a for a in db["ads"] if a["category"] == CATEGORIES[idx]]
    # Premium ilanlar öne
    ads.sort(key=lambda x: (not x.get("premium", False), x["id"]))

    if not ads:
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Geri", callback_data="browse")]])
        await q.edit_message_text("😔 Bu kategoride ilan yok.", reply_markup=kb)
        return BROWSE_CAT

    context.user_data["browse_ads"] = ads
    context.user_data["browse_idx"] = 0
    await _show_ad_card(q, context, ads, 0)
    return BROWSE_LIST

async def _show_ad_card(q, context, ads, idx):
    uid  = q.from_user.id
    db   = load()
    user = get_user(db, uid)
    ad   = ads[idx]
    prem = "💎 " if ad.get("premium") else ""

    text = (
        f"{prem}*{ad['title']}*\n\n"
        f"📂 {ad['category']}\n"
        f"📝 {ad['desc']}\n"
        f"💰 {ad['price']}\n"
        f"❤️ {ad.get('likes', 0)} beğeni\n"
        f"👤 @{ad['owner_user']}\n\n"
        f"_{idx+1}/{len(ads)}_"
    )
    nav = []
    if idx > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"bpage_{idx-1}"))
    if idx < len(ads) - 1:
        nav.append(InlineKeyboardButton("➡️", callback_data=f"bpage_{idx+1}"))

    rows = []
    if nav: rows.append(nav)
    rows.append([
        InlineKeyboardButton("❤️ Beğen", callback_data=f"like_{ad['id']}"),
        InlineKeyboardButton("💬 Satıcı", url=f"https://t.me/{ad['owner_user']}"),
    ])
    rows.append([
        InlineKeyboardButton("⬅️ Kategoriler", callback_data="browse"),
        InlineKeyboardButton("🏠 Menü",        callback_data="home"),
    ])

    if ad.get("photo"):
        try:
            await q.message.reply_photo(
                photo=ad["photo"], caption=text,
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(rows)
            )
            await q.message.delete()
        except Exception:
            await q.edit_message_text(text, parse_mode="Markdown",
                                       reply_markup=InlineKeyboardMarkup(rows))
    else:
        await q.edit_message_text(text, parse_mode="Markdown",
                                   reply_markup=InlineKeyboardMarkup(rows))

async def browse_page(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    q   = update.callback_query; await q.answer()
    idx = int(q.data.replace("bpage_", ""))
    ads = context.user_data.get("browse_ads", [])
    context.user_data["browse_idx"] = idx
    await _show_ad_card(q, context, ads, idx)
    return BROWSE_LIST

# ── Beğeni sistemi ────────────────────────────────────────────────────────────
async def like_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q      = update.callback_query; await q.answer()
    uid    = update.effective_user.id
    ad_id  = int(q.data.replace("like_", ""))
    db     = load()
    user   = get_user(db, uid)
    now    = datetime.now()

    # Normal kullanıcı: 2 günde 5 beğeni
    if not is_premium(user):
        two_days_ago = now - timedelta(days=2)
        recent = [
            l for l in user.get("likes_given", [])
            if datetime.fromisoformat(l["time"]) > two_days_ago
        ]
        if len(recent) >= 5:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
            await q.answer("⚠️ 2 günde 5 beğeni limiti doldu!", show_alert=True)
            return

    # İlanı bul ve beğen
    for ad in db["ads"]:
        if ad["id"] == ad_id:
            ad["likes"] = ad.get("likes", 0) + 1
            owner_key = str(ad["owner_id"])
            if owner_key in db["users"]:
                db["users"][owner_key]["likes_received"] = \
                    db["users"][owner_key].get("likes_received", 0) + 1
            break

    user.setdefault("likes_given", []).append({
        "ad_id": ad_id,
        "time" : now.isoformat()
    })
    save(db)
    await q.answer("❤️ Beğenildi!", show_alert=True)

# ── Kendi ilanlarım ───────────────────────────────────────────────────────────
async def my_ads_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q   = update.callback_query; await q.answer()
    uid = update.effective_user.id
    db  = load()
    user = get_user(db, uid)
    ads = [a for a in db["ads"] if a["owner_id"] == uid]

    if not ads:
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menü", callback_data="home")]])
        await q.edit_message_text("📋 Hiç ilanınız yok.", reply_markup=kb)
        return

    text = "📋 *İlanlarınız:*\n\n"
    rows = []
    for ad in ads[-10:]:
        text += f"• {ad['title']} — {ad['price']} ❤️{ad.get('likes',0)}\n"
        rows.append([InlineKeyboardButton(
            f"🗑️ {ad['title'][:20]}", callback_data=f"delad_{ad['id']}"
        )])
    rows.append([InlineKeyboardButton("🏠 Menü", callback_data="home")])
    await q.edit_message_text(text, parse_mode="Markdown",
                               reply_markup=InlineKeyboardMarkup(rows))

async def delete_ad_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q      = update.callback_query; await q.answer()
    uid    = update.effective_user.id
    ad_id  = int(q.data.replace("delad_", ""))
    db     = load()
    db["ads"] = [a for a in db["ads"] if not (a["id"] == ad_id and a["owner_id"] == uid)]
    save(db)
    await my_ads_cb(update, context)

# ── Home ──────────────────────────────────────────────────────────────────────
async def home_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

# ── Admin komutu ──────────────────────────────────────────────────────────────
async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    db    = load()
    users = len(db["users"])
    ads   = len(db["ads"])
    total = sum(u.get("balance", 0) for u in db["users"].values())
    await update.message.reply_text(
        f"👑 *Admin Panel*\n\n"
        f"👥 Kullanıcı: {users}\n"
        f"📝 İlan: {ads}\n"
        f"💰 Toplam bakiye: {round(total,4)} TMT",
        parse_mode="Markdown"
    )

async def give_premium_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Kullanım: /givepremium <user_id> <gün>")
        return
    uid  = str(args[0])
    days = int(args[1])
    db   = load()
    if uid in db["users"]:
        add_premium(db["users"][uid], days)
        save(db)
        await update.message.reply_text(f"✅ {uid} kullanıcısına {days} gün premium verildi.")

async def add_balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Kullanım: /addbalance <user_id> <miktar>")
        return
    uid    = str(args[0])
    amount = float(args[1])
    db     = load()
    if uid in db["users"]:
        db["users"][uid]["balance"] = round(db["users"][uid].get("balance", 0) + amount, 4)
        save(db)
        await update.message.reply_text(f"✅ {uid} kullanıcısına {amount} TMT eklendi.")

# ── Ana uygulama ──────────────────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # İlan ekleme konuşması
    add_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(add_ad_cb, pattern="^add_ad$")],
        states={
            AD_CATEGORY:    [CallbackQueryHandler(ad_set_cat,   pattern="^adcat_")],
            AD_TITLE:       [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_get_title)],
            AD_DESC:        [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_get_desc)],
            AD_PRICE:       [MessageHandler(filters.TEXT & ~filters.COMMAND, ad_get_price)],
            AD_PHOTO:       [
                MessageHandler(filters.PHOTO, ad_get_photo),
                CommandHandler("skip", ad_skip_photo),
                MessageHandler(filters.TEXT & ~filters.COMMAND, ad_skip_photo),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            CallbackQueryHandler(home_cb, pattern="^home$"),
        ],
        allow_reentry=True,
    )

    # İlan görüntüleme konuşması
    browse_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(browse_cb, pattern="^browse$")],
        states={
            BROWSE_CAT:  [CallbackQueryHandler(browse_set_cat, pattern="^bcat_")],
            BROWSE_LIST: [
                CallbackQueryHandler(browse_page, pattern="^bpage_"),
                CallbackQueryHandler(browse_cb,   pattern="^browse$"),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            CallbackQueryHandler(home_cb, pattern="^home$"),
        ],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start",       start))
    app.add_handler(CommandHandler("admin",       admin_cmd))
    app.add_handler(CommandHandler("givepremium", give_premium_cmd))
    app.add_handler(CommandHandler("addbalance",  add_balance_cmd))
    app.add_handler(add_conv)
    app.add_handler(browse_conv)
    app.add_handler(CallbackQueryHandler(profile_cb,   pattern="^profile$"))
    app.add_handler(CallbackQueryHandler(daily_cb,     pattern="^daily$"))
    app.add_handler(CallbackQueryHandler(withdraw_cb,  pattern="^withdraw$"))
    app.add_handler(CallbackQueryHandler(invite_cb,    pattern="^invite$"))
    app.add_handler(CallbackQueryHandler(premium_cb,   pattern="^premium$"))
    app.add_handler(CallbackQueryHandler(lang_cb,      pattern="^lang$"))
    app.add_handler(CallbackQueryHandler(setlang_cb,   pattern="^setlang_"))
    app.add_handler(CallbackQueryHandler(my_ads_cb,    pattern="^my_ads$"))
    app.add_handler(CallbackQueryHandler(delete_ad_cb, pattern="^delad_"))
    app.add_handler(CallbackQueryHandler(like_cb,      pattern="^like_"))
    app.add_handler(CallbackQueryHandler(home_cb,      pattern="^home$"))

    logger.info("Bot başladyldy 🚀")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main() 
