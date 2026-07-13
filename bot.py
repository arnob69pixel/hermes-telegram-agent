import os
import sys
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# --- SECTION 1: THE WEB DASHBOARD PING HOLDER ---
# Render expects a web server. This dummy Flask app keeps Render happy and awake.
app = Flask(__name__)

@app.route('/')
def home():
    return "Hermes Agent Framework Online & Listening via Telegram."

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

# --- SECTION 2: HERMES AGENT LOGIC ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY")
ALLOWED_USER_ID = os.environ.get("TELEGRAM_ALLOWED_USER_ID") # For security

ai_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_KEY,
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if ALLOWED_USER_ID and user_id != str(ALLOWED_USER_ID):
        await update.message.reply_text("❌ Access Denied: Unauthorized User.")
        return
    await update.message.reply_text("🤖 Hermes 3 (Nemotron Core) Agent is online 24/7! Give me a task.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if ALLOWED_USER_ID and user_id != str(ALLOWED_USER_ID):
        return

    user_text = update.message.text
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # Route to your custom choice: NVIDIA Nemotron 3 Ultra 
        response = ai_client.chat.completions.create(
            model="nvidia/nemotron-3-ultra-550b-a55b:free",
            messages=[
                {"role": "system", "content": "You are Hermes, an advanced autonomous agent task worker. Help the user automate their goals step-by-step."},
                {"role": "user", "content": user_text}
            ]
        )
        await update.message.reply_text(response.choices[0].message.content)
    except Exception as e:
        await update.message.reply_text(f"Agent Engine Error: {str(e)}")

def main():
    if not TELEGRAM_TOKEN or not OPENROUTER_KEY:
        print("Missing Environment Variables. Web shell holding...")
        return

    # Start the dummy web panel thread to keep the service from sleeping
    threading.Thread(target=run_flask, daemon=True).start()

    # Launch Telegram Bot Polling Loop
    tg_app = Application.builder().token(TELEGRAM_TOKEN).build()
    tg_app.add_handler(CommandHandler("start", start))
    tg_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Agent Thread running...")
    tg_app.run_polling()

if __name__ == "__main__":
    main()
