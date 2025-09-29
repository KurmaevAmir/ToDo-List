import requests

from .models import Task

from celery import shared_task
from django.conf import settings
from django.utils import timezone


@shared_task
def enqueue_due_notifications():
    """
    Задача Celery для постановки в очередь напоминаний о задачах.

    Выбирает задачи, у которых истёк срок выполнения, не выполнены и
    напоминание не отправлено до этого.

    Для каждой такой задачи ставит в очередь задачу отправки напоминания и
    помечает, что напоминание отправлено.
    """

    now = timezone.now()
    qs = Task.objects.filter(due_date__lte=now, completed=False,
                             notification_sent=False)

    for t in qs:
        send_task_reminder.delay(t.id)
        t.notification_sent = True
        t.save(update_fields=['notification_sent'])


@shared_task
def send_task_reminder(task_id):
    """
    Задача Celery для отправки напоминания о задаче.

    :param task_id: Идентификатор задачи.
    :raises: Исключение при работе с сетью или базой данных.
    """

    try:
        task = Task.objects.get(pk=task_id)
    except Task.DoesNotExist:
        task = None

    tg_id = None

    try:
        tg_id = int(task.user.telegram_id)
    except Exception:
        tg_id = None

    print(tg_id)
    payload = {
        'telegram_id': tg_id,
        'task_id': task.id,
        'title': task.title,
        'due_date': task.due_date.isoformat() if task.due_date else None,
    }

    notify_url = settings.NOTIFY_SERVICE_URL
    try:
        requests.post(notify_url, json=payload, timeout=5)
    except Exception:
        print('Ошибка отправки')
