import os
import json
import logging
import asyncio
from datetime import datetime
from typing import Dict, Any
from contextlib import asynccontextmanager
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from telegram import Update, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    ConversationHandler,
    filters,
    Application
)

# --- CONFIGURATION ---
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
DATA_DIR = "data"
MASTER_FILE = os.path.join(DATA_DIR, "all_submissions.json")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- SHARED DATA LOGIC ---
def save_submission(data: dict):
    submissions = []
    if os.path.exists(MASTER_FILE):
        with open(MASTER_FILE, 'r', encoding='utf-8') as f:
            try:
                submissions = json.load(f)
            except json.JSONDecodeError:
                submissions = []
    
    submissions.append(data)
    with open(MASTER_FILE, 'w', encoding='utf-8') as f:
        json.dump(submissions, f, ensure_ascii=False, indent=4)

# --- BOT LOGIC ---
(
    GAME_NAME, DEVELOPER, GENRE, PLATFORM,
    WORLD_TYPE, DIFFICULTY, FAVORITE_CHARACTER,
    REASONS,
    GP_RATING, PLOT_RATING, GRAPHICS_RATING, MUSIC_RATING,
    ADDITIONAL
) = range(13)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("👋 Привет! Давай заполним анкету о твоей любимой игре.\nСначала скажи название игры:")
    return GAME_NAME

async def game_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['game_name'] = update.message.text
    await update.message.reply_text("Кто разработчик/студия?")
    return DEVELOPER

async def developer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['developer'] = update.message.text
    await update.message.reply_text("Какой жанр у игры?")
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
    await update.message.reply_text("Напиши 3 причины, почему эта игра лучшая:")
    return REASONS

async def reasons(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['reasons'] = update.message.text
    await update.message.reply_text("🏆 Оценки (0-10). Начнем с геймплея:")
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
    await update.message.reply_text("💬 И последнее: напиши совет или крутой момент.")
    return ADDITIONAL

async def additional(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.message.from_user
    final_data = {
        "user_info": {"id": user.id, "username": user.username, "full_name": user.full_name},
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
        "additional": update.message.text,
        "timestamp": datetime.now().isoformat(),
        "source": "telegram"
    }
    save_submission(final_data)
    await update.message.reply_text(f"🎮 Готово! Твоя анкета по игре '{context.user_data['game_name']}' сохранена.")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Опрос отменен.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def setup_bot():
    if not TOKEN: return None
    application = ApplicationBuilder().token(TOKEN).build()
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
    return application

# --- WEB LOGIC ---
class GameWebSubmission(BaseModel):
    user_info: Dict[str, Any]
    game_info: Dict[str, str]
    style: Dict[str, str]
    reasons: str
    ratings: Dict[str, str]
    additional: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start Telegram Bot
    bot_app = setup_bot()
    if bot_app:
        await bot_app.initialize()
        await bot_app.start()
        await bot_app.updater.start_polling()
        app.state.bot_app = bot_app
        logger.info("🚀 Telegram Bot started alongside Web Server")
    
    yield
    
    # Shutdown: Stop Telegram Bot
    if hasattr(app.state, "bot_app"):
        await app.state.bot_app.updater.stop()
        await app.state.bot_app.stop()
        await app.state.bot_app.shutdown()
        logger.info("🛑 Telegram Bot stopped")

app = FastAPI(title="Game Quest AI - Combined", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/submit")
async def submit_questionnaire(submission: GameWebSubmission):
    try:
        final_data = submission.model_dump()
        final_data["timestamp"] = datetime.now().isoformat()
        final_data["source"] = "web"
        save_submission(final_data)
        return {"status": "success", "message": "Анкета успешно сохранена!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
