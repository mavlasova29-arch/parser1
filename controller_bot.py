import subprocess
from pathlib import Path
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler

# === НАСТРОЙКИ ===
BOT_TOKEN = "8590193134:AAF12iwemqk2YDAJhx8JIDkMw8I0TQ6X5Y8"

# Путь к парсеру
PARSER_FOLDER = Path("C:/Users/rechc/OneDrive/Desktop/TeamPARs")  # указываем полный путь
PARSER_SCRIPT = PARSER_FOLDER / "userbot_forwarder.py"

# Глобальная переменная для процесса парсера
parser_process = None

# ==== Функции запуска и остановки парсера ====
async def start_parser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global parser_process
    query = update.callback_query
    if parser_process and parser_process.poll() is None:
        await query.edit_message_text("Парсер уже запущен!")
        return

    # Проверяем, существует ли скрипт
    if not PARSER_SCRIPT.exists():
        await query.edit_message_text(f"Файл парсера не найден:\n{PARSER_SCRIPT}")
        return

    # Запускаем парсер
    parser_process = subprocess.Popen(
        ["python", str(PARSER_SCRIPT)],
        cwd=str(PARSER_FOLDER)
    )
    await query.edit_message_text("Парсер запущен ✅")

async def stop_parser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global parser_process
    query = update.callback_query
    if parser_process and parser_process.poll() is None:
        parser_process.terminate()
        parser_process = None
        await query.edit_message_text("Парсер остановлен 🛑")
    else:
        await query.edit_message_text("Парсер не запущен!")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Старт парсера", callback_data="start")],
        [InlineKeyboardButton("Стоп парсера", callback_data="stop")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Выбери действие:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "start":
        await start_parser(update, context)
    elif query.data == "stop":
        await stop_parser(update, context)

# ==== Запуск бота ====
if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("Бот-контроллер запущен...")
    app.run_polling()
