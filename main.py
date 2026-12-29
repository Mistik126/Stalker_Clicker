import asyncio
import os
import logging
from pyrogram import Client, filters
from pyrogram.errors import RPCError

# ========== 配置区 ==========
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
    # 1. 
    if not message.from_user or not message.from_user.is_bot:
        return

    # 2. 检查文字关键词（如果配置了）
    text = message.text or message.caption or ""
    if KEYWORD and KEYWORD.lower() not in text.lower():
        return

    # 3. 检查有没有 inline 键盘
    if not message.reply_markup or not message.reply_markup.inline_keyboard:
        return

    # 4. 遍历所有按钮，找“Забрать”
    for row in message.reply_markup.inline_keyboard:
        for button in row:
            if button.text and button.text.strip() == BUTTON_TEXT and button.callback_data:
                try:
                    await client.request_callback_answer(
                        chat_id=message.chat.id,
                        message_id=message.id,
                        callback_data=button.callback_data,
                    )
                    log.info(f"✅ 已点击「{BUTTON_TEXT}」| msg_id={message.id} | chat={message.chat.id}")
                except RPCError as e:
                    log.error(f"❌ 点击失败: {e}")
                except Exception as e:
                    log.error(f"❌ 未知错误: {e}")
                return  # 一条消息只点一次


async def main():
    log.info("🚀 启动 userbot，开始监听...")
    async with app:
        me = await app.get_me()
        log.info(f"登录账号: {me.first_name} (ID: {me.id})")
        # 保持运行
        await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
