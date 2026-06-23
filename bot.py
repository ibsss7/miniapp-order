import asyncio
import json
import logging
from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import Message, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = "8934959167:AAHiCtND7rEz1NlRDpr2rSlDkgR0a2VACPM"

# После деплоя на Railway/Vercel — вставь сюда URL твоей Mini App
WEBAPP_URL = "https://ibsss7.github.io/miniapp-order/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

# ID куда приходят заказы (твой Telegram ID)
ADMIN_ID = None  # Заполнится при первом /start

@router.message(CommandStart())
async def cmd_start(message: Message):
    global ADMIN_ID
    ADMIN_ID = message.from_user.id  # первый кто написал = админ (для теста)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🛍 Оформить заказ",
            web_app=WebAppInfo(url=WEBAPP_URL)
        )]
    ])

    await message.answer(
        "👋 Привет! Нажми кнопку чтобы оформить заказ:",
        reply_markup=kb
    )

@router.message(F.web_app_data)
async def handle_order(message: Message):
    try:
        data = json.loads(message.web_app_data.data)

        user = message.from_user
        text = (
            f"🛒 <b>Новый заказ!</b>\n\n"
            f"👤 Клиент: {user.full_name}"
            + (f" (@{user.username})" if user.username else "") + "\n"
            f"📋 <b>Детали:</b>\n"
            f"   Имя: {data.get('name', '—')}\n"
            f"   📞 Телефон: {data.get('phone', '—')}\n"
            f"   📍 Адрес: {data.get('address', '—')}\n"
            f"   📦 Товар: {data.get('product', '—')}"
        )

        # Отправить клиенту
        await message.answer("✅ Заказ принят! Мы свяжемся с вами.")

        # Отправить себе (админу)
        if ADMIN_ID and ADMIN_ID != message.from_user.id:
            await bot.send_message(ADMIN_ID, text, parse_mode="HTML")

        # Всегда дублируем себе в лог
        await message.answer(text, parse_mode="HTML")

    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
