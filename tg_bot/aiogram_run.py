import logging
from aiogram.types import BotCommand, BotCommandScopeDefault
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from create_bot import bot, dp, BASE_URL, WEBHOOK_PATH, HOST, PORT, ADMIN_ID
from handlers import start, tasks


async def set_commands() -> None:
    """
    Установка команд бота.
    """

    commands = [BotCommand(command='start', description='Старт')]
    await bot.set_my_commands(commands, BotCommandScopeDefault())


async def on_startup() -> None:
    """
    Действия при запуске бота: установка команд, установка вебхука,
    уведомление администратора.
    """

    await set_commands()
    await bot.set_webhook(f"{BASE_URL}{WEBHOOK_PATH}")
    await bot.send_message(chat_id=ADMIN_ID, text='Бот запущен!')


async def on_shutdown() -> None:
    """
    Действия при остановке бота: уведомление администратора, удаление вебхука,
    закрытие сессии.
    """

    await bot.send_message(chat_id=ADMIN_ID, text='Бот остановлен!')
    await bot.delete_webhook(drop_pending_updates=True)
    await bot.session.close()


async def internal_notify(request) -> web.Response:
    """
    Обработчик внутренних уведомлений.

    :param request: Запрос от внутреннего сервиса.
    :return: Ответ web.Response.
    :raises: Может вызывать исключения при отправке сообщения.
    """

    try:
        data = await request.json()
    except Exception:
        return web.Response(text='bad payload', status=400)

    tg_id = data.get('telegram_id')
    title = data.get('title')
    due_date = data.get('due_date')
    if not tg_id:
        return web.Response(text='Отсутствует telegram id', status=400)
    try:
        await bot.send_message(chat_id=int(tg_id), text=f'Напоминение: задача "{title}" наступила. Дедлайн: {due_date}')
    except Exception as e:
        return web.Response(text=f'Ошибка: {e}', status=500)
    return web.Response(text='ok')


def main() -> None:
    dp.include_router(start.router)
    dp.include_router(tasks.router)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    app = web.Application()

    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot
    )
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)

    app.router.add_post('/internal/notify/', internal_notify)

    setup_application(app, dp, bot=bot)

    web.run_app(app, host=HOST, port=PORT)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    main()
