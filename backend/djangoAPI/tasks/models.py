import ulid

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Расширенный класс пользователя.

    Атрибуты:
    telegram_id: Телеграм id пользователя.
    """

    telegram_id = models.BigIntegerField('Телеграм id', unique=True, null=True)


def _generate_ulid() -> str:
    """
    Генерация ULID - 26-символный ID
    """

    return str(ulid.new())


class Category(models.Model):
    """
    Модель категории.

    Атрибуты:
    - id: Идентификатор.
    - name: Название категории.
    """
    id = models.CharField(
        'Идентификатор',
        max_length=26,
        primary_key=True,
        default=_generate_ulid,
        editable=False
        )
    name = models.CharField('Тег', max_length=100)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Task(models.Model):
    """
    Модель задачи.

    Атрибуты:
    - id: Идентификатор.
    - title: Название задачи.
    - description: Описание задачи (опционально).
    - created_at: Дата создания задачи (автоматическая генерация)
    - due_date: Срок окончания задачи.
    - completed: Статус закрытия задачи.
    - notification_sent: Статус отправки напоминания.
    - user: PK к модели пользователя.
    - categories: M2M с моделью категорий.
    """

    id = models.CharField(
        'Идентификатор',
        max_length=26,
        primary_key=True,
        default=_generate_ulid,
        editable=False
    )
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    notification_sent = models.BooleanField(default=False)
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name='tasks',
        null=True
        )
    categories = models.ManyToManyField(
        Category,
        related_name='tasks',
        blank=True
        )

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'

    def __str__(self):
        return self.title
