from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from decouple import config

ADMIN_ID = config('ADMIN_ID')
BOT_TOKEN = config('BOT_TOKEN')
HOST = config("HOST")
PORT = int(config("PORT"))
WEBHOOK_PATH = f'/{BOT_TOKEN}'
BASE_URL = config("BASE_URL")
API_URL = config('API_URL')
REDIS_HOST = config('REDIS_HOST')
REDIS_PORT = int(config('REDIS_PORT'))

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='/tasks')],
        [KeyboardButton(text='/add')],
        [KeyboardButton(text='/help')],
    ],
    resize_keyboard=True
)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
