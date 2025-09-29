from .models import Category, Task
from rest_framework import serializers


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для модели Category."""

    class Meta:
        model = Category
        fields = ['id', 'name']


class TaskSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Task.

    Атрибуты:
    - category_names: Список названий категорий (только для записи).
    - categories: Сериализованные данные категорий (только для чтения).
    - due_date: Дата и время выполнения задачи в формате 'дд.мм.гггг чч:мм'.
    """

    category_names = serializers.ListField(
        child=serializers.CharField(), write_only=True, required=False
    )
    categories = CategorySerializer(many=True, read_only=True)
    due_date = serializers.DateTimeField(
        format='%d.%m.%Y %H:%M',
        input_formats=['%d.%m.%Y %H:%M'],
        required=False,
        allow_null=True
    )

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'created_at', 'due_date',
                  'completed', 'categories', 'category_names']

    def create(self, validated_data) -> Task:
        """
        Создание новой задачи,

        :param validated_data: Валидированные данные для записи задачи.
        :return: Созданная задача.
        """

        category_names = validated_data.pop('category_names', [])
        user = self.context['request'].user
        validated_data.pop('user')
        task = Task.objects.create(user=user, **validated_data)

        categories = []
        for name in category_names:
            cat, _ = Category.objects.get_or_create(name=name)
            categories.append(cat)
        if categories:
            task.categories.set(categories)

        return task

    def update(self, instance, validated_data) -> Task:
        """
        Обновление существующей задачи.

        :param instance: Экземпляр задачи для обновления.
        :param validated_data: Валидированные данные для обновления.
        :return: Обновлённая задача.
        """

        category_names = validated_data.pop('category_names', None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()

        if category_names is not None:
            categories = []
            for name in category_names:
                cat, _ = Category.objects.get_or_create(name=name)
                categories.append(cat)
            instance.categories.set(categories)
        return instance
