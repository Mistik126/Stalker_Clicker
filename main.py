import asyncio
import os
import logging
from pyrogram import Client, filters
from pyrogram.errors import RPCError

# ========== Настройки скрипта ==========
API_ID = int(os.getenv("TG_API_ID"))
API_HASH = os.getenv("TG_API_HASH")
SESSION_NAME = os.getenv("TG_SESSION_NAME", "spare")

# Целевая Группа：Введите ID（Отриц. Число）или @username
TARGET_CHAT = os.getenv("TG_TARGET_CHAT")

# Текст кнопки должен в точности совпадать с текстом, отправленным роботом
BUTTON_TEXT = os.getenv("TG_BUTTON_TEXT", "Забрать")

# Ключевые слова, которые должны быть включены в текст сообщения (необязательно, если оставить это поле пустым, то будет соответствовать только кнопка)
KEYWORD = os.getenv("TG_KEYWORD", "Артефакт")

# ========== Журнал Учёта Пидорасов ==========
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
log = logging.getLogger(__name__)

app = Client(
    name=SESSION_NAME,
    api_id=API_ID,
    api_hash=API_HASH,
    workdir=".",
)


@app.on_message(filters.group & filters.incoming)
async def auto_click(client: Client, message):
    """Прослушка группы, нажимаем нужную кпопку"""
    # 1. Реагируем только на ботов
    if not message.from_user or not message.from_user.is_bot:
        return

    # 2. ключевые слова в тексте（если есть）
    text = message.text or message.caption or ""
    if KEYWORD and KEYWORD.lower() not in text.lower():
        return

    # 3. Проверяем наличие inline кнопок
    if not message.reply_markup or not message.reply_markup.inline_keyboard:
        return

    # 4. Из кнопок выбрать “Забрать”
    for row in message.reply_markup.inline_keyboard:
        for button in row:
            if button.text and button.text.strip() == BUTTON_TEXT and button.callback_data:
                try:
                    await client.request_callback_answer(
                        chat_id=message.chat.id,
                        message_id=message.id,
                        callback_data=button.callback_data,
                    )
                    log.info(f"✅ Прожал「{BUTTON_TEXT}」| msg_id={message.id} | chat={message.chat.id}")
                except RPCError as e:
                    log.error(f"❌ Ошибка Нажатия: {e}")
                except Exception as e:
                    log.error(f"❌ Неизвестная Ошибка: {e}")
                return  # Что бы нажималось только один раз


async def main():
    log.info("🚀 Включаю userbot，слушаю...")
    async with app:
        me = await app.get_me()
        log.info(f"Вход в учетку: {me.first_name} (ID: {me.id})")
        # Продолжаем исполнять
        await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
