import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    ConversationHandler,
    filters,
)

# Load environment variables (TOKEN)
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# States for the conversation (based on the original README.md)
(
    GAME_NAME, DEVELOPER, GENRE, PLATFORM,
    WORLD_TYPE, DIFFICULTY, FAVORITE_CHARACTER,
    REASONS,
    GP_RATING, PLOT_RATING, GRAPHICS_RATING, MUSIC_RATING,
    ADDITIONAL
) = range(13)

DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Entry point: starts the questionnaire."""
    await update.message.reply_text(
        "👋 Привет! Давай заполним анкету о твоей любимой игре.\n"
        "Сначала скажи название игры:"
    )
    return GAME_NAME

async def game_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['game_id'] = str(datetime.now().timestamp())
    context.user_data['game_name'] = update.message.text
    await update.message.reply_text("Кто разработчик/студия?")
    return DEVELOPER

async def developer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['developer'] = update.message.text
    await update.message.reply_text("Какой жанр у игры? (RPG, Шутер, Стратегия и т.д.)")
    return GENRE

async def genre(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['genre'] = update.message.text
    await update.message.reply_text("На каких платформах играешь? (PC / Console / Mobile)")
    return PLATFORM

async def platform(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['platform'] = update.message.text
    await update.message.reply_text("Тип мира (Открытый / Линейный / Сессионный)?")
    return WORLD_TYPE

async def world_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['world_type'] = update.message.text
    await update.message.reply_text("Сложность от 1 до 10?")
    return DIFFICULTY

async def difficulty(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['difficulty'] = update.message.text
    await update.message.reply_text("Твой любимый персонаж?")
    return FAVORITE_CHARACTER

async def favorite_character(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['favorite_character'] = update.message.text
    await update.message.reply_text("Напиши 3 причины, почему эта игра лучшая (через запятую или в одном сообщении):")
    return REASONS

async def reasons(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['reasons'] = update.message.text
    await update.message.reply_text("🏆 Оценки (от 0 до 10).\n\nНачнем с геймплея:")
    return GP_RATING

async def gp_rating(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['gp_rating'] = update.message.text
    await update.message.reply_text("Оцени сюжет:")
    return PLOT_RATING

async def plot_rating(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['plot_rating'] = update.message.text
    await update.message.reply_text("Оцени графику:")
    return GRAPHICS_RATING

async def graphics_rating(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['graphics_rating'] = update.message.text
    await update.message.reply_text("Оцени музыку:")
    return MUSIC_RATING

async def music_rating(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['music_rating'] = update.message.text
    await update.message.reply_text("💬 И последнее: напиши свой крутой момент или совет новичкам.")
    return ADDITIONAL

async def additional(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['additional'] = update.message.text
    
    # Final structured data format
    user = update.message.from_user
    final_data = {
        "user_info": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name
        },
        "game_info": {
            "name": context.user_data['game_name'],
            "developer": context.user_data['developer'],
            "genre": context.user_data['genre'],
            "platform": context.user_data['platform']
        },
        "style": {
            "world_type": context.user_data['world_type'],
            "difficulty": context.user_data['difficulty'],
            "favorite_character": context.user_data['favorite_character']
        },
        "reasons": context.user_data['reasons'],
        "ratings": {
            "gameplay": context.user_data['gp_rating'],
            "plot": context.user_data['plot_rating'],
            "graphics": context.user_data['graphics_rating'],
            "music": context.user_data['music_rating']
        },
        "additional": context.user_data['additional'],
        "timestamp": datetime.now().isoformat()
    }
    
    # Save to master JSON file
    master_file = f"{DATA_DIR}/all_submissions.json"
    
    submissions = []
    if os.path.exists(master_file):
        with open(master_file, 'r', encoding='utf-8') as f:
            try:
                submissions = json.load(f)
            except json.JSONDecodeError:
                submissions = []
    
    submissions.append(final_data)
    
    with open(master_file, 'w', encoding='utf-8') as f:
        json.dump(submissions, f, ensure_ascii=False, indent=4)
    
    await update.message.reply_text(
        f"🎮 Готово! Твоя анкета по игре '{context.user_data['game_name']}' успешно записана в общий лог.\n\n"
        "Спасибо за участие! Чтобы начать заново, нажми /start."
    )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    await update.message.reply_text(
        "Опрос отменен. Ты всегда можешь вернуться и начать заново с помощью /start.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

def main():
    if not TOKEN:
        logger.error("❌ TOKEN не найден. Проверьте фал .env или установите переменную окружения TELEGRAM_TOKEN.")
        return

    # Build the BOT application
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Define conversation flow
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            GAME_NAME: [MessageHandler(filters.TEXT & (~filters.COMMAND), game_name)],
            DEVELOPER: [MessageHandler(filters.TEXT & (~filters.COMMAND), developer)],
            GENRE: [MessageHandler(filters.TEXT & (~filters.COMMAND), genre)],
            PLATFORM: [MessageHandler(filters.TEXT & (~filters.COMMAND), platform)],
            WORLD_TYPE: [MessageHandler(filters.TEXT & (~filters.COMMAND), world_type)],
            DIFFICULTY: [MessageHandler(filters.TEXT & (~filters.COMMAND), difficulty)],
            FAVORITE_CHARACTER: [MessageHandler(filters.TEXT & (~filters.COMMAND), favorite_character)],
            REASONS: [MessageHandler(filters.TEXT & (~filters.COMMAND), reasons)],
            GP_RATING: [MessageHandler(filters.TEXT & (~filters.COMMAND), gp_rating)],
            PLOT_RATING: [MessageHandler(filters.TEXT & (~filters.COMMAND), plot_rating)],
            GRAPHICS_RATING: [MessageHandler(filters.TEXT & (~filters.COMMAND), graphics_rating)],
            MUSIC_RATING: [MessageHandler(filters.TEXT & (~filters.COMMAND), music_rating)],
            ADDITIONAL: [MessageHandler(filters.TEXT & (~filters.COMMAND), additional)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    
    application.add_handler(conv_handler)
    
    print("🚀 Бот запущен... Ожидание сообщений.")
    application.run_polling()

if __name__ == '__main__':
    main()
