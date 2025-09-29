import os
import requests
import redis

from create_bot import API_URL, REDIS_HOST, REDIS_PORT

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)


def token_key(tg_id):
    """
    Генерация ключа для хранения токена в Redis.

    :param tg_id: Идентификатор пользователя в Telegram.
    :return: Ключ для хранения токена.
    """

    return f'tg:{tg_id}:token'


def save_token(tg_id, token) -> None:
    """
    Сохранение токена в Redis.

    :param tg_id: Идентификатор пользователя в Telegram.
    :param token: Токен для сохранения.
    :return: None
    """

    r.set(token_key(tg_id), token)


def get_token(tg_id):
    """
    Получение токена из Redis.

    :param tg_id: Идентификатор пользователя в Telegram.
    :return: Токен пользователя.
    """

    return r.get(token_key(tg_id))


def validate_token(token) -> bool:
    """
    Проверка валидности токена.

    :param token: Токен для проверки.
    :return: True, если токен валиден, иначе False.
    :raises: Может вызывать исключения при сетевом запросе.
    """

    headers = {'Authorization': f'Token {token}'}
    resp = requests.get(f'{API_URL}api/v1/tasks/', headers=headers)
    return resp.status_code == 200


def fetch_tasks(token):
    """
    Получение списка задач пользователя.

    :param token: Токен аутентификации.
    :return: Список задач.
    :raises: Может вызывать исключения при сетевом запросе.
    """

    headers = {'Authorization': f'Token {token}'}
    resp = requests.get(f'{API_URL}api/v1/tasks/', headers=headers, timeout=5)
    resp.raise_for_status()
    return resp.json()


def create_task(token, title, description=None, category_names=None,
                due_date=None):
    """
    Создание новой задачи.

    :param token: Токен аутентификации.
    :param title: Заголовок задачи.
    :param description: Описание задачи.
    :param category_names: Список категорий.
    :param due_date: Срок выполнения задачи.
    :return: Созданная задача в виде словаря.
    :raises: Может вызывать исключения при сетевом запросе.
    """

    headers = {'Authorization': f'Token {token}'}
    payload = {
        'title': title,
        'description': description or '',
        'category_names': category_names,
        'due_date': due_date
    }
    resp = requests.post(
        f'{API_URL}api/v1/tasks/',
        headers=headers,
        json=payload,
        timeout=5
    )
    resp.raise_for_status()
    return resp.json()
