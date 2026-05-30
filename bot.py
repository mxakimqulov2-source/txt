


import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# =============================================
# SOZLAMALAR
# =============================================

BOT_TOKEN = "8083202702:AAFNR0mBSVqvcJnOlcGZeC8rpuvMbX3Lr38"
OWNER_ID = 7165753437  # Sizning Telegram ID

# =============================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Foydalanuvchi ID larini saqlash uchun
user_messages = {}  # {owner_message_id: user_chat_id}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    await context.bot.send_message(
        chat_id=OWNER_ID,
        text=(
            f"🔔 <b>Yangi foydalanuvchi botni ishga tushirdi!</b>\n\n"
            f"👤 Ism: {user.full_name}\n"
            f"🆔 ID: <code>{user.id}</code>\n"
            f"📛 Username: @{user.username if user.username else 'yo\'q'}"
        ),
        parse_mode="HTML",
    )

    await update.message.reply_text(
        "👋 Salom!\n\n"
        "Bu anonim xabar yetkazish boti.\n"
        "Menga xabar yozing — u anonim tarzda yetkaziladi. ✉️"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.message

    # Agar xabar egasi (owner) javob yozsa
    if user.id == OWNER_ID:
        # Reply qilingan xabarga javob qaytarish
        if message.reply_to_message:
            original_msg_id = message.reply_to_message.message_id
            if original_msg_id in user_messages:
                target_user_id = user_messages[original_msg_id]
                try:
                    await context.bot.send_message(
                        chat_id=target_user_id,
                        text=f"📨 <b>Sizga javob keldi:</b>\n\n{message.text}",
                        parse_mode="HTML",
                    )
                    await message.reply_text("✅ Javob yuborildi!")
                except Exception as e:
                    await message.reply_text(f"❌ Yuborib bo'lmadi: {e}")
            else:
                await message.reply_text("❌ Bu xabar kimdan ekanini topolmadim.")
        return

    # Oddiy foydalanuvchi xabari
    caption = (
        f"📩 <b>Yangi anonim xabar</b>\n\n"
        f"👤 Kimdan: {user.full_name}\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"📛 Username: @{user.username if user.username else 'yo\'q'}\n"
        f"─────────────────\n"
    )

    try:
        sent = None

        if message.text:
            sent = await context.bot.send_message(
                chat_id=OWNER_ID,
                text=caption + f"💬 <b>Xabar:</b>\n{message.text}",
                parse_mode="HTML",
            )
        elif message.photo:
            sent = await context.bot.send_photo(
                chat_id=OWNER_ID,
                photo=message.photo[-1].file_id,
                caption=caption + (f"🖼 Rasm\n📝 {message.caption}" if message.caption else "🖼 Rasm"),
                parse_mode="HTML",
            )
        elif message.video:
            sent = await context.bot.send_video(
                chat_id=OWNER_ID,
                video=message.video.file_id,
                caption=caption + (f"🎥 Video\n📝 {message.caption}" if message.caption else "🎥 Video"),
                parse_mode="HTML",
            )
        elif message.voice:
            sent = await context.bot.send_voice(
                chat_id=OWNER_ID,
                voice=message.voice.file_id,
                caption=caption + "🎤 Ovozli xabar",
                parse_mode="HTML",
            )
        elif message.document:
            sent = await context.bot.send_document(
                chat_id=OWNER_ID,
                document=message.document.file_id,
                caption=caption + f"📎 Fayl: {message.document.file_name}",
                parse_mode="HTML",
            )
        elif message.sticker:
            sent = await context.bot.send_message(
                chat_id=OWNER_ID,
                text=caption + "🎭 Sticker yubordi",
                parse_mode="HTML",
            )
            await context.bot.send_sticker(
                chat_id=OWNER_ID,
                sticker=message.sticker.file_id,
            )
        else:
            sent = await context.bot.send_message(
                chat_id=OWNER_ID,
                text=caption + "❓ Noma'lum turdagi xabar",
                parse_mode="HTML",
            )

        # Xabar ID ni saqlash (javob qaytarish uchun)
        if sent:
            user_messages[sent.message_id] = user.id

    except Exception as e:
        logger.error(f"Xabar yuborishda xatolik: {e}")

    await update.message.reply_text("✅ Xabaringiz anonim tarzda yetkazildi!")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    logger.info("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()







