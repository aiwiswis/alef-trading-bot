import os
import logging
import hashlib
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from telegram.error import TelegramError

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@aleftr"
CHANNEL_LINK = "https://t.me/aleftr"
PORT = int(os.getenv("PORT", "10000"))
HOST = os.getenv("RENDER_EXTERNAL_HOSTNAME")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def join_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 عضویت در کانال", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ بررسی عضویت", callback_data="check_sub")]
    ])

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 مدیریت ریسک", callback_data="risk"),
         InlineKeyboardButton("💰 سود و زیان", callback_data="pnl")],
        [InlineKeyboardButton("📚 آموزش ترید", callback_data="learn"),
         InlineKeyboardButton("🧠 روان‌شناسی", callback_data="psychology")],
        [InlineKeyboardButton("📖 اصطلاحات بازار", callback_data="terms")],
        [InlineKeyboardButton("📣 کانال الف", url=CHANNEL_LINK)]
    ])

def back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 منوی اصلی", callback_data="menu")]])

async def is_member(context, user_id):
    try:
        member = await context.bot.get_chat_member(CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except TelegramError:
        logger.exception("Membership check failed")
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status = await is_member(context, update.effective_user.id)
    if status is True:
        await update.effective_message.reply_text(
            "🟢 ALEF TRADING\n\nبه پنل الف خوش اومدی. یکی از امکانات زیر رو انتخاب کن:",
            reply_markup=main_keyboard())
    elif status is False:
        await update.effective_message.reply_text(
            "🚀 برای استفاده از ربات، اول عضو کانال الف شو و بعد عضویتت رو بررسی کن.",
            reply_markup=join_keyboard())
    else:
        await update.effective_message.reply_text(
            "فعلاً امکان بررسی عضویت نیست. کمی بعد دوباره /start رو بفرست.")

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    status = await is_member(context, q.from_user.id)
    if status is not True:
        if status is False:
            await q.edit_message_text("🔒 ابتدا عضو کانال الف شو.", reply_markup=join_keyboard())
        else:
            await q.answer("بررسی عضویت ممکن نیست؛ بعداً دوباره تلاش کن.", show_alert=True)
        return

    if q.data == "check_sub":
        await q.edit_message_text("✅ عضویتت تأیید شد!", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🚀 ورود به پنل", callback_data="menu")]]))
    elif q.data == "menu":
        await q.edit_message_text("🟢 ALEF TRADING\nامکانات موردنظرت رو انتخاب کن:", reply_markup=main_keyboard())
    elif q.data == "risk":
        context.user_data["mode"] = "balance"
        await q.edit_message_text("📊 موجودی حساب به دلار رو وارد کن (مثلاً 1000).", reply_markup=back_keyboard())
    elif q.data == "pnl":
        context.user_data["mode"] = "entry"
        await q.edit_message_text("💰 قیمت ورود رو وارد کن (مثلاً 2000).", reply_markup=back_keyboard())
    elif q.data == "learn":
        await q.edit_message_text(
            "📚 نکات آموزشی\n\n۱. قبل از ورود، حد ضرر را مشخص کن.\n۲. بدون برنامه معامله نکن.\n۳. ریسک را محدود نگه دار.\n۴. معاملاتت را در ژورنال ثبت کن.\n\nاین محتوا آموزشی است، نه توصیه خرید یا فروش.",
            reply_markup=back_keyboard())
    elif q.data == "psychology":
        await q.edit_message_text(
            "🧠 روان‌شناسی معامله‌گری\n\n• از روی ترس و هیجان تصمیم نگیر.\n• برای جبران ضرر عجله نکن.\n• به برنامه‌ات پایبند باش.\n• گاهی معامله نکردن بهترین تصمیم است.",
            reply_markup=back_keyboard())
    elif q.data == "terms":
        await q.edit_message_text(
            "📖 اصطلاحات\n\nSL: حد ضرر\nTP: حد سود\nEntry: نقطه ورود\nLeverage: اهرم\nSpread: اختلاف قیمت خرید و فروش\nRisk/Reward: نسبت ریسک به بازده",
            reply_markup=back_keyboard())

async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status = await is_member(context, update.effective_user.id)
    if status is not True:
        await update.effective_message.reply_text("برای استفاده از امکانات، ابتدا /start رو بزن.")
        return
    mode = context.user_data.get("mode")
    try:
        number = float(update.effective_message.text.strip().replace(",", "."))
        if number <= 0:
            raise ValueError
    except ValueError:
        await update.effective_message.reply_text("لطفاً یک عدد معتبر و بزرگ‌تر از صفر وارد کن.")
        return

    if mode == "balance":
        context.user_data["balance"] = number
        context.user_data["mode"] = "risk_percent"
        await update.effective_message.reply_text("درصد ریسک رو وارد کن (مثلاً 1).")
    elif mode == "risk_percent":
        balance = context.user_data["balance"]
        amount = balance * number / 100
        context.user_data.clear()
        await update.effective_message.reply_text(
            f"📊 مبلغ ریسک برنامه‌ریزی‌شده: ${amount:,.2f}\nاین مقدار تضمین‌کننده نتیجه معامله نیست.",
            reply_markup=back_keyboard())
    elif mode == "entry":
        context.user_data["entry"] = number
        context.user_data["mode"] = "exit"
        await update.effective_message.reply_text("قیمت خروج رو وارد کن.")
    elif mode == "exit":
        entry = context.user_data["entry"]
        change = number - entry
        context.user_data.clear()
        await update.effective_message.reply_text(
            f"💰 تغییر قیمت برای موقعیت خرید: {change:+.4f} ({change / entry * 100:+.2f}%)\n"
            "کارمزد، اهرم و اندازه موقعیت لحاظ نشده‌اند.",
            reply_markup=back_keyboard())
    else:
        await update.effective_message.reply_text("از دکمه‌های منو استفاده کن یا /start رو بفرست.",
                                                   reply_markup=main_keyboard())

def main():
    if not TOKEN or not HOST:
        raise RuntimeError("BOT_TOKEN یا RENDER_EXTERNAL_HOSTNAME تنظیم نشده است.")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    path = hashlib.sha256(TOKEN.encode()).hexdigest()[:32]
    secret = WEBHOOK_SECRET or path
    app.run_webhook(listen="0.0.0.0", port=PORT, url_path=path,
                    webhook_url=f"https://{HOST}/{path}", secret_token=secret,
                    drop_pending_updates=True)

if __name__ == "__main__":
    main()
