import os
import logging
from datetime import datetime, timezone

from telegram import (
    Update, ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, ContextTypes, filters
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

SERVICE, DETAILS, NAME, PHONE, CONFIRM = range(5)

SERVICES = [
    "تست امنیت سایت/سرور با مجوز",
    "بررسی امنیت حساب تلگرام خودم",
    "ساخت ربات تلگرام اختصاصی",
    "ساخت بات لینک‌ساز معمولی",
    "سایر خدمات دیجیتال مجاز",
]

def main_menu():
    return ReplyKeyboardMarkup(
        [[s] for s in SERVICES] + [["لغو سفارش"]],
        resize_keyboard=True
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! به سامانه ثبت سفارش خوش اومدی.\\n"
        "نوع خدمت موردنظرت رو انتخاب کن:",
        reply_markup=main_menu()
    )
    return SERVICE

async def choose_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text.strip()
    if choice == "لغو سفارش":
        await update.message.reply_text("ثبت سفارش لغو شد.", reply_markup=ReplyKeyboardMarkup([["/start"]], resize_keyboard=True))
        return ConversationHandler.END
    if choice not in SERVICES:
        await update.message.reply_text("لطفاً یکی از گزینه‌های منو رو انتخاب کن.")
        return SERVICE
    context.user_data["service"] = choice
    await update.message.reply_text("توضیحات سفارش و جزئیات موردنیازت رو بنویس:")
    return DETAILS

async def details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["details"] = update.message.text.strip()
    await update.message.reply_text("اسم یا نامی که باهاش صدات کنیم چیه؟")
    return NAME

async def name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["customer_name"] = update.message.text.strip()
    keyboard = ReplyKeyboardMarkup(
        [[KeyboardButton("ارسال شماره تماس", request_contact=True)], ["فعلاً شماره نمی‌دم"], ["لغو سفارش"]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await update.message.reply_text(
        "شماره تماس رو می‌تونی ارسال کنی یا از این مرحله رد بشی:",
        reply_markup=keyboard
    )
    return PHONE

async def phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "لغو سفارش":
        await update.message.reply_text("ثبت سفارش لغو شد.", reply_markup=ReplyKeyboardMarkup([["/start"]], resize_keyboard=True))
        return ConversationHandler.END
    if update.message.contact:
        contact = update.message.contact
        context.user_data["phone"] = contact.phone_number
    else:
        context.user_data["phone"] = "ارائه نشده"
    user = update.effective_user
    summary = (
        "🧾 پیش‌نمایش سفارش\\n\\n"
        f"خدمت: {context.user_data['service']}\\n"
        f"توضیحات: {context.user_data['details']}\\n"
        f"نام: {context.user_data['customer_name']}\\n"
        f"شماره تماس: {context.user_data['phone']}\\n"
        f"شناسه تلگرام: @{user.username if user.username else 'ندارد'}\\n"
        f"User ID: {user.id}\\n\\n"
        "برای ارسال سفارش، تأیید رو بزن."
    )
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("تأیید و ارسال سفارش", callback_data="confirm"),
        InlineKeyboardButton("لغو", callback_data="cancel")
    ]])
    await update.message.reply_text(summary, reply_markup=keyboard)
    return CONFIRM

async def confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "cancel":
        await query.edit_message_text("سفارش لغو شد.")
        return ConversationHandler.END

    if not ADMIN_CHAT_ID:
        await query.edit_message_text("تنظیمات مدیر کامل نیست. لطفاً بعداً دوباره تلاش کن.")
        logger.error("ADMIN_CHAT_ID is not set")
        return ConversationHandler.END

    user = update.effective_user
    order_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    order = (
        f"📥 سفارش جدید | شماره {order_id}\\n\\n"
        f"خدمت: {context.user_data.get('service')}\\n"
        f"توضیحات: {context.user_data.get('details')}\\n"
        f"نام مشتری: {context.user_data.get('customer_name')}\\n"
        f"شماره تماس: {context.user_data.get('phone')}\\n"
        f"تلگرام: @{user.username if user.username else 'ندارد'}\\n"
        f"User ID: {user.id}"
    )
    try:
        await context.bot.send_message(chat_id=int(ADMIN_CHAT_ID), text=order)
        await query.edit_message_text("✅ سفارشت ثبت شد و برای صاحب ربات ارسال شد.")
    except Exception:
        logger.exception("Could not send order to admin")
        await query.edit_message_text("ارسال سفارش انجام نشد. لطفاً کمی بعد دوباره امتحان کن.")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ثبت سفارش لغو شد.", reply_markup=ReplyKeyboardMarkup([["/start"]], resize_keyboard=True))
    return ConversationHandler.END

def main():
    if not TOKEN or not ADMIN_CHAT_ID:
        raise RuntimeError("BOT_TOKEN and ADMIN_CHAT_ID environment variables are required.")
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            SERVICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, choose_service)],
            DETAILS: [MessageHandler(filters.TEXT & ~filters.COMMAND, details)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, name)],
            PHONE: [MessageHandler((filters.CONTACT | (filters.TEXT & ~filters.COMMAND)), phone)],
            CONFIRM: [CallbackQueryHandler(confirm, pattern="^(confirm|cancel)$")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )
    app.add_handler(conv)
    app.run_polling()

if __name__ == "__main__":
    main()
