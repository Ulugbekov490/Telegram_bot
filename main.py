import asyncio
import hashlib
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.pymongo import PyMongoStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

import admin
import database as db
import user
from config import BOT_TOKEN

WEBHOOK_PATH = "/webhook"
# Telegram har so'rovda shu maxfiy kalitni yuboradi, begona so'rovlar rad etiladi
SECRET = hashlib.sha256(BOT_TOKEN.encode()).hexdigest()
BASE_URL = os.environ.get("RENDER_EXTERNAL_URL")  # Render o'zi beradi

bot = Bot(token=BOT_TOKEN)
# holatlar (ro'yxatdan o'tish bosqichi) MongoDB'da saqlanadi, server uxlasa ham yo'qolmaydi
dp = Dispatcher(storage=PyMongoStorage(client=db.client, db_name="murojaat_bot"))

# admin router birinchi turadi, aks holda admin xabarlari user routerga tushib ketishi mumkin
dp.include_routers(admin.router, user.router)


async def on_startup(bot: Bot):
    await bot.set_webhook(BASE_URL + WEBHOOK_PATH, secret_token=SECRET)


async def polling():
    await bot.delete_webhook()
    await dp.start_polling(bot)


def main():
    if not BASE_URL:  # kompyuterda ishga tushirilganda
        asyncio.run(polling())
        return

    dp.startup.register(on_startup)
    app = web.Application()
    SimpleRequestHandler(dispatcher=dp, bot=bot, secret_token=SECRET).register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)
    web.run_app(app, host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
