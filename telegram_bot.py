"""Telegram email collector for Nova5ki11.

Requires TELEGRAM_BOT_TOKEN, GOOGLE_SHEET_ID and GOOGLE_SERVICE_ACCOUNT_JSON.
The service account must have Editor access to the target spreadsheet.
"""
import os, re, json, logging
from datetime import datetime, timezone
from pathlib import Path
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, ContextTypes, filters
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
EMAIL_RE = re.compile(r"(?i)^[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$")
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def sheets_service():
    raw = os.environ['GOOGLE_SERVICE_ACCOUNT_JSON']
    p = Path(raw)
    info = json.loads(p.read_text(encoding='utf-8')) if p.exists() else json.loads(raw)
    creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    return build('sheets', 'v4', credentials=creds, cache_discovery=False)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Отправьте email одним сообщением — я добавлю его в лист «Задача 2».')

async def collect_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    email = update.message.text.strip()
    if not EMAIL_RE.fullmatch(email):
        await update.message.reply_text('Не похоже на корректный email. Отправьте адрес в формате name@example.com.')
        return
    try:
        service = context.application.bot_data['sheets']
        sheet_id = os.environ['GOOGLE_SHEET_ID']
        user = update.effective_user
        values = [[datetime.now(timezone.utc).isoformat(), email, user.id if user else '', user.username or '' if user else '']]
        service.spreadsheets().values().append(
            spreadsheetId=sheet_id, range="'Задача 2'!A:D",
            valueInputOption='USER_ENTERED', insertDataOption='INSERT_ROWS', body={'values': values}
        ).execute()
        await update.message.reply_text('Готово: email добавлен в таблицу.')
    except Exception:
        logging.exception('Could not append email')
        await update.message.reply_text('Не удалось записать email. Администратор должен проверить подключение таблицы.')

async def main():
    token = os.environ['TELEGRAM_BOT_TOKEN']
    app = Application.builder().token(token).build()
    app.bot_data['sheets'] = sheets_service()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, collect_email))
    await app.initialize(); await app.start()
    await app.updater.start_polling()
    logging.info('Bot is polling')
    import asyncio
    await asyncio.Event().wait()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
