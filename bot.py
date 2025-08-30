import requests
from bs4 import BeautifulSoup
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, Bot
from telegram.ext import CallbackContext, CommandHandler, CallbackQueryHandler, Updater
import os
import re

# گرفتن توکن و چت آی‌دی از محیط
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
URL = 'https://ledc.ir/خاموشیهای-برنامه-ریزی-شده'

# استخراج مناطق بروجرد از سایت
def get_borujerd_keywords():
    response = requests.get(URL)
    soup = BeautifulSoup(response.text, 'html.parser')
    rows = soup.find_all('tr')
    keywords = set()

    for row in rows:
        text = row.get_text(strip=True)
        if 'بروجرد' in text:
            match = re.search(r'(بروجرد[^\s،]*)', text)
            if match:
                keywords.add(match.group(1))

    return sorted(keywords)

# ساخت دکمه‌ها
def start(update: Update, context: CallbackContext):
    keywords = get_borujerd_keywords()
    keyboard = [[InlineKeyboardButton(k, callback_data=k)] for k in keywords]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text('✅ لطفاً منطقه مورد نظر را انتخاب کنید:', reply_markup=reply_markup)

# نمایش اطلاعات منطقه انتخاب‌شده
def button(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()
    selected_keyword = query.data

    response = requests.get(URL)
    soup = BeautifulSoup(response.text, 'html.parser')
    rows = soup.find_all('tr')
    filtered = [row.get_text(strip=True) for row in rows if selected_keyword in row.get_text()]

    if filtered:
        message = f"📍 اطلاعات مربوط به «{selected_keyword}»:\n" + "\n".join(filtered)
    else:
        message = f"❌ اطلاعاتی برای «{selected_keyword}» یافت نشد."

    query.edit_message_text(text=message)

# اجرای ربات
def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CallbackQueryHandler(button))

    updater.start_polling()
    updater.idle()

main()