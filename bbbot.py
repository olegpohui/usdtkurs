import requests
import asyncio
from aiogram import Bot
from datetime import datetime, timezone, timedelta
import logging
from xml.etree import ElementTree

# ===== ВАШИ ДАННЫЕ =====
BOT_TOKEN = "8783742657:AAHUCQyfARwGzGluj_J-FRaKGKugKTLfbOE"
CHANNEL_ID = -1003949588919  # Отрицательное число!
SEND_HOUR = 12      # Час отправки
SEND_MINUTE = 30     # Минута отправки
# ========================

# Московское время UTC+3
MOSCOW_OFFSET = timedelta(hours=3)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
bot = Bot(token=BOT_TOKEN)

def get_moscow_time():
    """Возвращает текущее время по Москве"""
    return datetime.now(timezone.utc) + MOSCOW_OFFSET

async def get_usd_rate_cbr():
    """Получает курс USD с сайта ЦБ РФ"""
    url = "https://www.cbr.ru/scripts/XML_daily.asp"
    try:
        response = requests.get(url, timeout=15)
        response.encoding = 'windows-1251'
        root = ElementTree.fromstring(response.text)
        
        for valute in root.findall('Valute'):
            if valute.find('CharCode').text == 'USD':
                value = valute.find('Value').text
                rate = float(value.replace(',', '.'))
                logging.info(f"Курс USD от ЦБ: {rate} ₽")
                return rate
        return None
    except Exception as e:
        logging.error(f"Ошибка ЦБ: {e}")
        return None

async def send_daily_rate():
    """Отправка курса в канал"""
    logging.info("=== НАЧИНАЮ ОТПРАВКУ ===")
    print(f"ID канала: {CHANNEL_ID}")
    print(f"Тип ID: {type(CHANNEL_ID)}")
    
    rate = await get_usd_rate_cbr()
    
    if rate:
        now = get_moscow_time()
        current_time = now.strftime("%d.%m.%Y в %H:%M")
        
        message = (
            f"🏦 *Курс USDT (по курсу ЦБ РФ)*\n\n"
            f"💰 1 USDT = {rate} ₽\n"
            f"🕒 {current_time} по Москве\n"
            f"#usdt #курс"
        )
        
        try:
            result = await bot.send_message(
                chat_id=CHANNEL_ID, 
                text=message, 
                parse_mode="Markdown"
            )
            print(f"✅ ОТПРАВЛЕНО! ID сообщения: {result.message_id}")
            logging.info("Сообщение отправлено")
        except Exception as e:
            print(f"❌ ОШИБКА ОТПРАВКИ: {e}")
            logging.error(f"Ошибка: {e}")
    else:
        print("❌ Не удалось получить курс")
        logging.error("Курс не получен")

async def main():
    print(f"Бот запущен. Канал: {CHANNEL_ID}")
    print(f"Будет отправлено в {SEND_HOUR:02d}:{SEND_MINUTE:02d} по Москве")
    
    # ОТПРАВЛЯЕМ СРАЗУ ДЛЯ ТЕСТА (потом удали эту строку)
    await send_daily_rate()
    
    # Основной цикл (раскомментируй после теста)
    # while True:
    #     now = get_moscow_time()
    #     if now.hour == SEND_HOUR and now.minute == SEND_MINUTE:
    #         await send_daily_rate()
    #         await asyncio.sleep(61)
    #     await asyncio.sleep(30)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")