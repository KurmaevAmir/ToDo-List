import requests

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from api_client import save_token

from create_bot import API_URL, main_keyboard

router = Router()

@router.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    Обработчик команды /start.

    Регистрирует пользователя в системе по telegram_id и сохраняет токен.

    :param message: Объект сообщения от пользователя.
    :return: None
    :raises: Может вызывать исключения при сетевых запросах.
    """

    telegram_id = message.from_user.id
    username = message.from_user.username or str(telegram_id)

    data = {'telegram_id': telegram_id, 'username': username}
    response = requests.post(
        f'{API_URL}api/v1/auth/telegram/',
        json=data
    )

    if response.status_code == 200:
        token = response.json().get('token')
        save_token(telegram_id, token)
        await message.answer(f'Привет, <b>{message.from_user.full_name}</b>!',
                             reply_markup=main_keyboard)
    else:
        await message.answer('Произошла ошибка!')
