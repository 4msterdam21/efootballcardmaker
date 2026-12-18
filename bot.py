
import os
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ConversationHandler, ContextTypes, filters
)

PHOTO, NAME, RATING, POSITION = range(4)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚽ Добро пожаловать в eFootball Card Maker!\n"
        "Напиши /card, чтобы создать карточку."
    )

async def card(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📸 Отправь фото футболиста.")
    return PHOTO

async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = await update.message.photo[-1].get_file()
    data = await photo.download_as_bytearray()
    context.user_data["photo"] = bytes(data)
    await update.message.reply_text("✍️ Напиши имя футболиста.")
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("⭐ Напиши рейтинг, например 104.")
    return RATING

async def get_rating(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["rating"] = update.message.text
    await update.message.reply_text("⚽ Напиши позицию, например CF.")
    return POSITION

async def get_position(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = context.user_data["name"]
    rating = context.user_data["rating"]
    position = update.message.text

    img = Image.new("RGB", (700, 1000), (35, 12, 8))
    draw = ImageDraw.Draw(img)

    for y in range(1000):
        draw.line((0, y, 700, y),
                  fill=(45 + int(y / 20), 12, 5))

    player = Image.open(
        BytesIO(context.user_data["photo"])
    ).convert("RGB")
    player.thumbnail((650, 680))
    img.paste(player, ((700-player.width)//2, 90))

    try:
        big = ImageFont.truetype("DejaVuSans-Bold.ttf", 65)
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 38)
    except OSError:
        big = ImageFont.load_default()
        font = ImageFont.load_default()

    draw.text((35, 25), rating, fill="yellow", font=big)
    draw.text((35, 730), name, fill="white", font=font)
    draw.text((35, 790), position, fill="yellow", font=font)
    draw.text((180, 900), "eFOOTBALL CARD", fill="white", font=font)

    output = BytesIO()
    img.save(output, format="PNG")
    output.seek(0)

    await update.message.reply_photo(
        photo=output,
        caption="🔥 Твоя карточка готова!"
    )

    context.user_data.clear()
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Создание отменено.")
    return ConversationHandler.END

def main():
    token = os.environ["BOT_TOKEN"]
    base_url = os.environ["RENDER_EXTERNAL_URL"]
    secret = os.environ["WEBHOOK_SECRET"]

    app = Application.builder().token(token).build()

    conversation = ConversationHandler(
        entry_points=[CommandHandler("card", card)],
        states={
            PHOTO: [MessageHandler(filters.PHOTO, get_photo)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            RATING: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_rating)],
            POSITION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_position)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conversation)

    app.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        url_path="telegram",
        webhook_url=base_url + "/telegram",
        secret_token=secret
    )

if __name__ == "__main__":
    main()
