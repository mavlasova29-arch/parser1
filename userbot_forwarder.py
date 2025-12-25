# userbot_forwarder.py

import asyncio
import html
import json
import os
from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaDocument, MessageMediaPhoto, User

# === ТВОИ НАСТРОЙКИ ===
API_ID = 23920400
API_HASH = "fa4bdbf5d9cbf62fdbfc96d6362677d3"

# Группа
TARGET_CHANNEL = -1003417674174     # https://t.me/c/3417674174/
TOPIC_ID = 3                        # топик "парсер"

SESSION_NAME = "userbot_forwarder"
SEEN_FILE = "seen_users.json"
# ========================


# ==== Загрузка списка уже отправленных пользователей ====
if os.path.exists(SEEN_FILE):
    with open(SEEN_FILE, "r", encoding="utf-8") as f:
        seen_users = set(json.load(f))
else:
    seen_users = set()


client = TelegramClient(SESSION_NAME, API_ID, API_HASH)


# ==== Утилиты ====

def escape(text: str):
    return html.escape(text or "")


def profile_link(sender):
    if not sender:
        return ("<unknown>", "")

    username = getattr(sender, "username", None)
    if username:
        return (f"@{username}", f"https://t.me/{username}")

    name = (getattr(sender, "first_name", "") + " " + getattr(sender, "last_name", "")).strip()
    if not name:
        name = f"user{sender.id}"

    return (name, f"tg://user?id={sender.id}")


def save_seen():
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(list(seen_users), f, ensure_ascii=False, indent=2)


# ==== Главный обработчик входящих сообщений ====
@client.on(events.NewMessage(incoming=True))
async def handler(event):
    try:
        sender = await event.get_sender()
        if not sender:
            return

        # Игнорируем ботов
        if isinstance(sender, User) and getattr(sender, "bot", False):
            return

        user_id = sender.id

        # Если уже отправляли — не отправляем повторно
        if user_id in seen_users:
            return

        # Запоминаем пользователя
        seen_users.add(user_id)
        save_seen()

        username_display, profile_url = profile_link(sender)

        # Формируем сообщение
        parts = []
        parts.append(f"<b>{escape(username_display)}</b> — <a href=\"{escape(profile_url)}\">профиль</a>")

        chat = await event.get_chat()
        chat_username = getattr(chat, "username", None)
        chat_title = getattr(chat, "title", "") or chat_username or ""

        if chat_title:
            parts.append(f"Чат: <i>{escape(chat_title)}</i>")

        if chat_username:  # публичный чат
            msg_link = f"https://t.me/{chat_username}/{event.message.id}"
            parts.append(f"🔗 Сообщение: {msg_link}")
        else:
            parts.append("🔒 Приватный чат — ссылка недоступна")

        parts.append("")

        msg = event.message
        if msg.message:
            parts.append(escape(msg.message))
        else:
            if msg.media:
                if isinstance(msg.media, MessageMediaDocument):
                    parts.append("[документ]")
                elif isinstance(msg.media, MessageMediaPhoto):
                    parts.append("[фото]")
                else:
                    parts.append("[media]")
            else:
                parts.append("[пустое сообщение]")

        final_text = "\n".join(parts)

        # Отправляем в нужный топик
        await client.send_message(
            TARGET_CHANNEL,
            final_text,
            parse_mode="html",
            link_preview=False,
            comment_to=TOPIC_ID
        )

    except Exception as e:
        print("Ошибка обработчика:", e)


# ==== Запуск ====

async def main():
    print("Запуск userbot...")
    await client.start()

    me = await client.get_me()
    print(f"Авторизован как: {me.first_name} (ID={me.id})")
    print(f"Отправка в группу: {TARGET_CHANNEL}")
    print(f"Топик (thread): {TOPIC_ID}")
    print("Бот работает. Ожидаю входящих сообщений...")

    await client.run_until_disconnected()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Остановка бота.")
