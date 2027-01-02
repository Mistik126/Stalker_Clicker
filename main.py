import asyncio
import os
import logging
from pyrogram import Client, filters
from pyrogram.errors import RPCError

# ========== Настройки скрипта ==========
API_ID = int(os.getenv("TG_API_ID"))
API_HASH = os.getenv("TG_API_HASH")
SESSION_NAME = os.getenv("TG_SESSION_NAME", "spare")

# Целевая Группа: ID (отрицательное число) или @username
TARGET_CHAT = os.getenv("TG_TARGET_CHAT")

# Текст кнопки должен в точности совпадать с текстом, отправленным ботом
BUTTON_TEXT = os.getenv("TG_BUTTON_TEXT", "Забрать")

# Ключевые слова (необязательно)
KEYWORD = os.getenv("TG_KEYWORD", "Артефакт")

# ========== Логирование ==========
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
log = logging.getLogger(__name__)

# ВАЖНО: workdir="/data" — файл сессии лежит в постоянном хранилище Amvera
app = Client(
    name=SESSION_NAME,
    api_id=API_ID,
    api_hash=API_HASH,
    workdir="/data",
)

# Флаг: уже нажали — больше не слушаем
clicked = asyncio.Event()


@app.on_message(filters.group & filters.incoming)
async def auto_click(client: Client, message):
    """Слушаем группу, жмём кнопку один раз и останавливаемся"""
    if clicked.is_set():
        return

    # 1. Только сообщения от ботов
    if not message.from_user or not message.from_user.is_bot:
        return

    # 2. Проверка целевой группы (если указана)
    if TARGET_CHAT:
        chat_match = False
        if TARGET_CHAT.lstrip("-").isdigit():
            chat_match = (message.chat.id == int(TARGET_CHAT))
        else:
            username = TARGET_CHAT.lstrip("@").lower()
            chat_username = (message.chat.username or "").lower()
            chat_match = (chat_username == username)
        if not chat_match:
            return

    # 3. Ключевые слова
    text = message.text or message.caption or ""
    if KEYWORD and KEYWORD.lower() not in text.lower():
        return

    # 4. Inline-кнопки
    if not message.reply_markup or not message.reply_markup.inline_keyboard:
        return

    # 5. Ищем кнопку "Забрать"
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
                    clicked.set()  # помечаем, что нажали
                    # Останавливаем клиент
                    await client.stop()
                    log.info("🛑 Кнопка нажата — userbot остановлен.")
                except RPCError as e:
                    log.error(f"❌ Ошибка нажатия: {e}")
                except Exception as e:
                    log.error(f"❌ Неизвестная ошибка: {e}")
                return


async def main():
    log.info("🚀 Включаю userbot, слушаю...")
    await app.start()
    me = await app.get_me()
    log.info(f"Вход в аккаунт: {me.first_name} (ID: {me.id})")
    # Ждём, пока не нажмём кнопку (или пока не остановят извне)
    await clicked.wait()
    log.info("✅ Работа завершена.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Остановлено вручную.")
