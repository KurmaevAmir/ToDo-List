from .models import Task, Category
from django.contrib import admin


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Административный интерфейс для модели Category.

    Атрибуты:
    - list_display: Поля, отображаемые в списке объектов.
    - search_fields: Поля, по которым осуществляется поиск.
    """

    list_display = ('id', 'name')
    search_fields = ('name', )


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """
    Административный интерфейс для модели Task.

    Атрибуты:
    - list_display: Поля, отображаемые в списке объектов.
    - list_filter: Поля, по которым можно отфильтровать список объектов.
    - search_fields: Поля, по которым осуществляется поиск.
    """

    list_display = ('id', 'title', 'user', 'created_at',
                    'due_date', 'completed')
    list_filter = ('created_at', 'due_date', 'completed',)
    search_fields = ('title', 'description')
