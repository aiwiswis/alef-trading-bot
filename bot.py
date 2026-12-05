import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
)
from telegram.error import TelegramError

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@aleftr"
CHANNEL_LINK = "https://t.me/aleftr"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def join_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 عضویت در کانال", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ بررسی عضویت", callback_data="check_sub")]
    ])


def main_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📊 مدیریت ریسک", callback_data="risk"),
            InlineKeyboardButton("💰 سود و زیان", callback_data="pnl")
        ],
        [
            InlineKeyboardButton("📚 آموزش ترید", callback_data="learn"),
            InlineKeyboardButton("🧠 روان‌شناسی", callback_data="psychology")
        ],
        [InlineKeyboardButton("📖 اصطلاحات بازار", callback_data="terms")],
        [InlineKeyboardButton("📣 کانال الف", url=CHANNEL_LINK)]
    ])


def back_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 بازگشت به منوی اصلی", callback_data="menu")]
    ])


async def is_member(context: ContextTypes.DEFAULT_TYPE, user_id: int):
    """Return True/False; return None if Telegram cannot verify membership."""
    try:
        member = await context.bot.get_chat_member(CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except TelegramError:
        logger.exception("Could not check channel membership")
        return None


async def send_join_message(message):
    await message.reply_text(
        "🚀 به ALEF TRADING خوش اومدی!\n\n"
        "برای استفاده از امکانات ربات، ابتدا عضو کانال الف شو "
        "و بعد روی «بررسی عضویت» بزن.\n\n"
        "📢 کانال رسمی: @aleftr",
        reply_markup=join_keyboard()
    )


async def show_menu(message):
    await message.reply_text(
        "🟢 ALEF TRADING\n\n"
        "به پنل اختصاصی الف خوش اومدی.\n"
        "یکی از امکانات زیر رو انتخاب کن:",
        reply_markup=main_keyboard()
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    status = await is_member(context, update.effective_user.id)

    if status is True:
        await show_menu(update.effective_message)
    elif status is False:
        await send_join_message(update.effective_message)
    else:
        await update.effective_message.reply_text(
            "⚠️ فعلاً نتونستم عضویتت رو بررسی کنم. "
            "چند لحظه دیگه دوباره دستور /start رو بفرست."
        )


async def handle_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    action = query.data

    # Re-check membership whenever a user uses the bot.
    status = await is_member(context, user_id)
    if status is not True:
        if status is False:
            await query.edit_message_text(
                "🔒 برای استفاده از ربات باید عضو کانال الف باشی.",
                reply_markup=join_keyboard()
            )
        else:
            await query.answer(
                "امکان بررسی عضویت نیست؛ کمی بعد دوباره امتحان کن.",
                show_alert=True
            )
        return

    if action == "check_sub":
        await query.edit_message_text(
            "✅ عضویتت تأیید شد!\n\nبه ALEF TRADING خوش اومدی.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🚀 ورود به پنل", callback_data="menu")]
            ])
        )
    elif action == "menu":
        await query.edit_message_text(
            "🟢 ALEF TRADING\n\nیکی از امکانات زیر رو انتخاب کن:",
            reply_markup=main_keyboard()
        )
    elif action == "risk":
        context.user_data["mode"] = "risk_balance"
        await query.edit_message_text(
            "📊 ماشین‌حساب مدیریت ریسک\n\n"
            "موجودی حساب رو به دلار وارد کن.\n"
            "مثال: 1000",
            reply_markup=back_keyboard()
        )
    elif action == "pnl":
        context.user_data["mode"] = "pnl_entry"
        await query.edit_message_text(
            "💰 محاسبه سود و زیان\n\n"
            "قیمت ورود رو وارد کن.\nمثال: 2000",
            reply_markup=back_keyboard()
        )
    elif action == "learn":
        await query.edit_message_text(
            "📚 آموزش کوتاه ترید\n\n"
            "۱. قبل از ورود، سناریوی معامله و حد ضرر را مشخص کن.\n"
            "۲. بدون برنامه وارد معامله نشو.\n"
            "۳. مدیریت ریسک از پیش‌بینی جهت بازار مهم‌تر است.\n"
            "۴. نتیجه معاملات را در ژورنال ثبت و مرور کن.\n\n"
            "این مطالب آموزشی‌اند و توصیه خرید یا فروش نیستند.",
            reply_markup=back_keyboard()
        )
    elif action == "psychology":
        await query.edit_message_text(
            "🧠 روان‌شناسی معامله‌گری\n\n"
            "• از روی ترس置 یا هیجان تصمیم نگیر.\n"
            "• بعد از چند ضرر، برای جبران عجله نکن.\n"
            "• به حد ضرر و برنامه از پیش تعیین‌شده پایبند باش.\n"
            "• گاهی معامله نکردن بهترین تصمیم است.",
            reply_markup=back_keyboard()
        )
    elif action == "terms":
        await query.edit_message_text(
            "📖 اصطلاحات پرکاربرد\n\n"
            "• SL: حد ضرر\n"
            "• TP: حد سود\n"
            "• Entry: نقطه ورود\n"
            "• Leverage: اهرم\n"
            "• Spread: اختلاف قیمت خرید و فروش\n"
            "• Risk/Reward: نسبت ریسک به بازده\n"
            "• Lot: حجم معامله",
            reply_markup=back_keyboard()
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status = await is_member(context, update.effective_user.id)
    if status is not True:
        if status is False:
            await send_join_message(update.effective_message)
        else:
            await update.effective_message.reply_text(
                "⚠️ فعلاً امکان بررسی عضویت وجود نداره."
            )
        return

    mode = context.user_data.get("mode")
    raw = update.effective_message.text.strip()

    try:
        value = float(raw.replace(",", "."))
        if value <= 0:
            raise ValueError
    except ValueError:
        await update.effective_message.reply_text(
            "لطفاً یک عدد معتبر و بزرگ‌تر از صفر وارد کن."
        )
        return

    if mode == "risk_balance":
        context.user_data["balance"] = value
        context.user_data["mode"] = "risk_percent"
        await update.effective_message.reply_text(
            "درصد ریسک هر معامله رو وارد کن.\nمثال: 1"
        )
    elif mode == "risk_percent":
        balance = context.user_data["balance"]
        risk_amount = balance * value / 100
        context.user_data.clear()
        await update.effective_message.reply_text(
            f"📊 نتیجه محاسبه\n\n"
            f"موجودی حساب: ${balance:,.2f}\n"
            f"درصد ریسک: {value:g}%\n"
            f"مبلغ ریسک مجاز: ${risk_amount:,.2f}\n\n"
            "این عدد سقف زیان برنامه‌ریزی‌شده است، نه تضمین نتیجه معامله.",
            reply_markup=back_keyboard()
        )
    elif mode == "pnl_entry":
        context.user_data["entry"] = value
        context.user_data["mode"] = "pnl_exit"
        await update.effective_message.reply_text(
            "قیمت خروج رو وارد کن.\nمثال: 2050"
        )
    elif mode == "pnl_exit":
        entry = context.user_data["entry"]
        pnl = value - entry
        percent = (pnl / entry) * 100
        context.user_data.clear()
        label = "سود" if pnl > 0 else ("زیان" if pnl < 0 else "بدون تغییر")
        await update.effective_message.reply_text(
            f"💰 نتیجه محاسبه (برای موقعیت خرید)\n\n"
            f"قیمت ورود: {entry:,.4f}\n"
            f"قیمت خروج: {value:,.4f}\n"
            f"تغییر قیمت: {pnl:+,.4f}\n"
            f"درصد تغییر: {percent:+.2f}%\n"
            f"وضعیت: {label}\n\n"
            "کارمزد، اهرم و اندازه موقعیت در این محاسبه لحاظ نشده‌اند.",
            reply_markup=back_keyboard()
        )
    else:
        await update.effective_message.reply_text(
            "از دکمه‌های منو استفاده کن یا /start رو بفرست.",
            reply_markup=main_keyboard()
        )


def main():
    if not TOKEN:
        raise RuntimeError("متغیر محیطی BOT_TOKEN تنظیم نشده است.")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("ALEF TRADING bot is starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
