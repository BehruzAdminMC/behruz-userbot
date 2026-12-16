import asyncio
from telethon import TelegramClient, events
from telethon.tl.types import (
    UserStatusOnline,
    MessageEntityCustomEmoji,
)

# ==========================================
# SHU YERGA O'ZINGIZNING MA'LUMOTLARNI YOZING
# ==========================================
API_ID = 37646412
API_HASH = "770009dd7c51006772ffe9fb09c24969"
PHONE = "+998943474788"

# Matnlar (oxirida oddiy emoji turibdi)
SALOM_MATNI = "Assalomu alaykum ❤️"
ONLINE_MATNI = "ʙᴇʜʀᴜᴢ_ᴀᴅᴍɪɴ_ᴍᴄ 24/7 online savol va aytmoqchi bo'lgan gaplarizni yozib keting ʙᴇʜʀᴜᴢ_ᴀᴅᴍɪɴ_ᴍᴄ albata ko'rib chiqadi ❤️❤️❤️"

# AGAR PREMIUM EMOJI ISHLATMOQCHI BO'LSANGIZ:
# Quyidagi None o'rniga Premium emojining raqamli document_id sini yozing (masalan: 5368324170671202286)
# Akkauntingizda Telegram Premium bo'lishi shart!
PREMIUM_ID_SALOM = None
PREMIUM_ID_KUTING = None
PREMIUM_ID_ONLINE = None

client = TelegramClient("behruz_userbot", API_ID, API_HASH)

# Har bir chat uchun holatni saqlaymiz:
# chat_id -> {"offline_step": 0, "online_notified": False}
chat_holati: dict[int, dict] = {}


async def men_onlinemanmi() -> bool:
    """Akkaunt hozir Telegram'da online bo'lsa True qaytaradi."""
    me = await client.get_me()
    status = getattr(me, "status", None)
    return isinstance(status, UserStatusOnline)


async def chat_tarixi_boshmi(chat_entity, current_msg_id: int) -> bool:
    """Chat yangi boshlangan yoki tarixi tozalangan bo'lsa True qaytaradi."""
    messages = await client.get_messages(chat_entity, limit=5)
    old_messages = [m for m in messages if m.id != current_msg_id]
    return len(old_messages) == 0


async def xabar_yuborish(event, text: str, custom_emoji_id: int | None):
    """Agar custom_emoji_id berilgan bo'lsa matn oxiriga Premium emoji qo'shadi, bo'lmasa oddiy yuboradi."""
    if custom_emoji_id:
        # Matn oxiridagi oddiy emojini (oxirgi 2 belgi) Premium emoji bilan almashtiramiz
        base_text = text.rsplit(" ", 1)[0] + " ⭐"
        # UTF-16 uzunligini hisoblaymiz (Telegram entity offsetlari uchun)
        offset = len(base_text.encode("utf-16-le")) // 2 - 1
        entities = [
            MessageEntityCustomEmoji(
                offset=offset,
                length=1,
                document_id=custom_emoji_id,
            )
        ]
        await event.reply(base_text, formatting_entities=entities)
    else:
        await event.reply(text)


@client.on(events.NewMessage(incoming=True))
async def handler(event: events.NewMessage.Event):
    # Faqat shaxsiy chatlar uchun
    if not event.is_private:
        return

    sender = await event.get_sender()
    if not sender or getattr(sender, "bot", False) or getattr(sender, "support", False):
        return

    chat_id = event.chat_id

    # Agar chat tarixi tozalangan bo'lsa, holatni 0 dan boshlaymiz
    if await chat_tarixi_boshmi(chat_id, event.id):
        chat_holati[chat_id] = {"offline_step": 0, "online_notified": False}

    state = chat_holati.setdefault(chat_id, {"offline_step": 0, "online_notified": False})
    online = await men_onlinemanmi()

    if online:
        # Siz ONLINE bo'lsangiz -> 1 marta online ekanligingizni yozadi
        if not state["online_notified"]:
            state["online_notified"] = True
            await xabar_yuborish(event, ONLINE_MATNI, PREMIUM_ID_ONLINE)
    else:
        # Siz OFFLINE bo'lsangiz -> 1-xabarda salom, 2-xabarda "kuting" yozadi
        state["online_notified"] = False
        if state["offline_step"] == 0:
            state["offline_step"] = 1
            await xabar_yuborish(event, SALOM_MATNI, PREMIUM_ID_SALOM)
        elif state["offline_step"] == 1:
            state["offline_step"] = 2
            await xabar_yuborish(event, KUTING_MATNI, PREMIUM_ID_KUTING)


async def main():
    await client.start(phone=lambda: PHONE)
    print("Userbot ishga tushdi! (1-salom, 2-kuting, online xabar tayyor)")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())