import os
import sys
import logging
import secrets
import string
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# 1. Setup Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 2. Grab Token from Environment Variable
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    logger.critical("ERROR: TELEGRAM_BOT_TOKEN environment variable is missing!")
    sys.exit("Exiting: Token missing.")

# --- Utility Command Handlers ---

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Greets the user and explains how to interact with the bot."""
    welcome_text = (
        "👋 **Welcome to DevToolbox Bot!**\n\n"
        "I am a zero-external-API utility bot running inside a continuous background worker.\n\n"
        "**Available Commands:**\n"
        "📌 /password - Generate a secure random password\n"
        "📌 /timestamp - Get current UTC time and Unix epoch\n"
        "📌 /help - Show this guide\n\n"
        "💡 *Or just send me any text message to get character count and casing variations!*"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Displays instructions."""
    await start_command(update, context)

async def password_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Generates a secure password entirely locally using secrets module."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    password = "".join(secrets.choice(alphabet) for _ in range(16))
    
    response = (
        "🔑 **Secure Password Generated:**\n"
        f"`{password}`\n\n"
        "_(16 characters, letters, digits, and special symbols)_"
    )
    await update.message.reply_text(response, parse_mode="Markdown")

async def timestamp_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Calculates timestamps natively."""
    now = datetime.utcnow()
    epoch = int(now.timestamp())
    
    response = (
        "🕒 **Current System Time (UTC):**\n"
        f"• Human Readable: `{now.strftime('%Y-%m-%d %H:%M:%S')} UTC`\n"
        f"• Unix Epoch: `{epoch}`"
    )
    await update.message.reply_text(response, parse_mode="Markdown")

# --- Text processing Handler ---

async def handle_text_processing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Processes plain user text natively without calling any external services."""
    user_text = update.message.text
    
    char_count = len(user_text)
    word_count = len(user_text.split())
    upper_case = user_text.upper()
    lower_case = user_text.lower()
    
    # Cap message length to prevent spam or crash
    if char_count > 500:
        processed_text = "_(Text clipped for preview)_"
    else:
        processed_text = user_text
        
    response = (
        "📊 **Text Analytics Tool**\n"
        "---"
        f"\n🔢 **Length:** {char_count} characters | 📝 **Words:** {word_count}\n\n"
        f"🔠 **UPPERCASE:**\n`{upper_case}`\n\n"
        f"🔡 **lowercase:**\n`{lower_case}`"
    )
    await update.message.reply_text(response, parse_mode="Markdown")

# --- Runtime Entry ---

def main():
    """Starts the bot using Long Polling."""
    logger.info("Initializing Telegram Application Builder...")
    
    # Build the application
    application = Application.builder().token(TOKEN).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("password", password_command))
    application.add_handler(CommandHandler("timestamp", timestamp_command))
    
    # Listen to normal text strings (excluding commands)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_processing))

    # Run polling. This loops indefinitely in your Background Worker.
    logger.info("Bot is active and polling updates from Telegram servers...")
    application.run_polling()

if __name__ == "__main__":
    main()
