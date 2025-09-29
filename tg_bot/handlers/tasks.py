from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, \
    CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from datetime import datetime

from api_client import get_token, create_task, fetch_tasks
from create_bot import main_keyboard

router = Router()

add_task_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Начать ввод задачи",
                              callback_data="start_add_task")]
    ]
)


class AddTaskState(StatesGroup):
    """
    Группа состояний для добавления задачи.

    Атрибуты:
    - waiting_for_task_input: Ожидание ввода задачи.
    """

    waiting_for_task_input = State()


@router.message(F.text.lower() == "/add")
async def add_task_prompt(message: Message):
    """
    Обработчик команды /add. Предлагает начать ввод задачи.

    :param message: Объект сообщения от пользователя.
    :return: None
    """

    await message.answer(
        "Нажмите кнопку, чтобы начать ввод задачи:",
        reply_markup=add_task_kb
    )


@router.callback_query(F.data == "start_add_task")
async def start_add_task_cb(callback: CallbackQuery,
                            state: FSMContext) -> None:
    """
    Обработчик callback запроса для начала ввода задачи.

    :param callback: Callback запрос.
    :param state: Состояние FSM.
    """
    await callback.message.answer(
        "Введите задачу в формате:\n"
        "Название задачи; Описание задачи; Категория1, Категория2; ДД.MM.ГГГГ ЧЧ:ММ"
    )
    await state.set_state(AddTaskState.waiting_for_task_input)
    await callback.answer()


@router.message(AddTaskState.waiting_for_task_input)
async def process_task_input(message: Message, state: FSMContext) -> None:
    """
    Обработчик ввода задачи. Парсит введенные данные и создает задачу.

    :param message: Объект сообщения от пользователя.
    :param state: Состояние FSM.
    :raises: Может вызывать исключения при создании задачи.
    """

    token = get_token(message.from_user.id)
    if not token:
        await message.answer("Сначала отправьте токен /token <API_TOKEN>",
                             reply_markup=main_keyboard)
        await state.clear()
        return

    segments = [s.strip() for s in message.text.split(";")]
    title = segments[0] if len(segments) > 0 else ""
    description = segments[1] if len(segments) > 1 else ""
    cats = [c.strip() for c in segments[2].split(",")] if len(segments) > 2 and \
                                                          segments[
                                                              2].strip() else []
    due = segments[3] if len(segments) > 3 and segments[3].strip() else None

    due_str = None
    if due:
        try:
            due_dt = datetime.strptime(due, "%d.%m.%Y %H:%M")
            due_str = due_dt.strftime("%d.%m.%Y %H:%M")
        except ValueError:
            await message.answer(
                "Неверный формат даты. Используйте ДД.MM.ГГГГ ЧЧ:ММ",
                reply_markup=main_keyboard)
            await state.clear()
            return

    try:
        create_task(token, title=title, description=description,
                    category_names=cats, due_date=due_str)
        await message.answer("Задача создана!", reply_markup=main_keyboard)
    except Exception:
        await message.answer(
            "Ошибка создания задачи: возможно вы не указали все "
            "обязательные параметры",
            reply_markup=main_keyboard)

    await state.clear()


@router.message(F.text.lower() == "/tasks")
async def cmd_tasks(message: Message):
    """
    Обработчик команды /tasks. Показывает список задач пользователя.

    :param message: Объект сообщения от пользователя.
    :return: None
    :raises: Может вызывать исключения при получении задач.
    """

    token = get_token(message.from_user.id)
    if not token:
        await message.answer("Сначала отправьте токен /token API_TOKEN",
                             reply_markup=main_keyboard)
        return

    try:
        tasks = fetch_tasks(token)
    except Exception as e:
        await message.answer(f"Ошибка получения задач: {e}",
                             reply_markup=main_keyboard)
        return

    if not tasks:
        await message.answer("У вас нет задач.", reply_markup=main_keyboard)
        return

    lines = []
    for task in tasks:
        title = task.get('title', 'Без названия')
        description = task.get('description') or 'Отсутствует'
        created_at = task.get('created_at', '-')
        due_date = task.get('due_date')
        completed = task.get('completed', False)
        categories = task.get('categories', [])

        cats = ", ".join(c.get("name", "") for c in categories) or "-"

        status = 'Выполнено' if completed else 'В процессе'
        due_date_line = f"<i>Дедлайн</i>: {due_date}\n" if due_date else ""

        lines.append(
            f"- <b>{title}</b>\n"
            f"<i>Описание</i>:\n{description}\n\n"
            f"<i>Статус выполнения</i>: {status}\n"
            f"<i>Создано</i>: {created_at}\n"
            f"{due_date_line}"
            f"<i>Категории</i>: {cats}"
        )

    await message.answer("\n\n".join(lines), reply_markup=main_keyboard)


@router.message(F.text.lower() == "/help")
async def cmd_help(message: Message):
    """
    Обработчик команды /help. Показывает справку по командам.

    :param message: Объект сообщения от пользователя.
    :return: None
    """
    help_text = (
        "Доступные команды:\n\n"
        "/tasks - показать все ваши задачи\n"
        "/add - добавить новую задачу\n"
        "/help - показать это сообщение\n\n"
        "Пример создания задачи:\n"
        "Название задачи; Описание задачи; Категория1, Категория2; "
        "29.09.2025 18:50\n"
        "Обязательное поле: название задачи\n"
        "Необязательные: описание, категории, дедлайн"
    )
    await message.answer(help_text, reply_markup=main_keyboard)
