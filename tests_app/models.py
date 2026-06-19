from django.conf import settings
from django.db import models


class Test(models.Model):
    title = models.CharField('Название', max_length=200)
    slug = models.SlugField('Ключ', unique=True)
    purpose = models.TextField('Цель', blank=True)
    description = models.TextField('Описание', blank=True)
    target_audience = models.CharField('Целевая аудитория', max_length=200, blank=True)
    age_min = models.IntegerField('Возраст от', blank=True, null=True)
    age_max = models.IntegerField('Возраст до', blank=True, null=True)
    is_published = models.BooleanField('Опубликован', default=False)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Изменён', auto_now=True)

    class Meta:
        verbose_name = 'Тест'
        verbose_name_plural = 'Тесты'

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPES = [
        ('choice', 'Один выбор'),
        ('multiple', 'Множественный выбор'),
        ('scale', 'Шкала'),
        ('text', 'Текст'),
    ]
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions', verbose_name='Тест')
    text = models.TextField('Текст вопроса')
    question_type = models.CharField('Тип', max_length=20, choices=QUESTION_TYPES, default='choice')
    order = models.IntegerField('Порядок', default=0)
    is_required = models.BooleanField('Обязательный', default=True)
    alternative_text = models.TextField('Альтернативная формулировка', blank=True)
    simplicity_score = models.FloatField('Рейтинг понятности', default=5.0)
    response_count = models.IntegerField('Кол-во ответов', default=0)

    class Meta:
        verbose_name = 'Вопрос'
        verbose_name_plural = 'Вопросы'
        ordering = ['order']

    def __str__(self):
        return f'{self.test.title} — {self.text[:80]}'


class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options', verbose_name='Вопрос')
    text = models.CharField('Текст', max_length=300)
    value = models.IntegerField('Значение', default=0)
    order = models.IntegerField('Порядок', default=0)
    traits = models.ManyToManyField('core.Trait', blank=True, verbose_name='Качества')

    class Meta:
        verbose_name = 'Вариант ответа'
        verbose_name_plural = 'Варианты ответов'
        ordering = ['order']

    def __str__(self):
        return self.text


class TestSession(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'В процессе'),
        ('completed', 'Завершён'),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        blank=True, null=True, verbose_name='Пользователь',
    )
    test = models.ForeignKey(Test, on_delete=models.CASCADE, verbose_name='Тест')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='in_progress')
    started_at = models.DateTimeField('Начало', auto_now_add=True)
    completed_at = models.DateTimeField('Завершён', blank=True, null=True)

    class Meta:
        verbose_name = 'Сессия теста'
        verbose_name_plural = 'Сессии тестов'

    def __str__(self):
        user = self.user or 'Аноним'
        return f'{user} — {self.test.title} ({self.status})'


class QuestionAlternative(models.Model):
    THEMES = [
        ('daily', 'Быт / Повседневность'),
        ('school', 'Школа / Учёба'),
        ('games', 'Игры / Хобби'),
        ('job', 'Профессии / Работа'),
        ('sport', 'Спорт / Активность'),
        ('science', 'Наука / Технологии'),
        ('art', 'Искусство / Творчество'),
        ('travel', 'Путешествия / Природа'),
        ('digital', 'Digital / IT'),
        ('media', 'Медиа / Блогинг'),
        ('startup', 'Стартапы / Бизнес'),
        ('eco', 'Экология / ESG'),
    ]
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='alternatives', verbose_name='Вопрос')
    text_a = models.CharField('Вариант А', max_length=300)
    text_b = models.CharField('Вариант Б', max_length=300)
    trait_a = models.ForeignKey('core.Trait', on_delete=models.CASCADE, related_name='+', verbose_name='Качество А')
    trait_b = models.ForeignKey('core.Trait', on_delete=models.CASCADE, related_name='+', verbose_name='Качество Б')
    order = models.IntegerField('Порядок', default=0)
    theme = models.CharField('Тема', max_length=20, choices=THEMES, default='daily', db_index=True)

    class Meta:
        verbose_name = 'Альтернативная пара'
        verbose_name_plural = 'Альтернативные пары'

    def __str__(self):
        return f'{self.question} — alt #{self.order}'


class Answer(models.Model):
    session = models.ForeignKey(TestSession, on_delete=models.CASCADE, related_name='answers', verbose_name='Сессия')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name='Вопрос')
    option = models.ForeignKey(AnswerOption, on_delete=models.CASCADE, blank=True, null=True, verbose_name='Ответ')
    text_value = models.TextField('Текстовый ответ', blank=True)
    time_spent = models.IntegerField('Время ответа (с)', default=0)
    custom_trait = models.ForeignKey('core.Trait', on_delete=models.SET_NULL, blank=True, null=True, verbose_name='Качество (свой ответ)')
    used_alternative = models.ForeignKey(QuestionAlternative, on_delete=models.SET_NULL, blank=True, null=True, verbose_name='Альтернатива')
    alternative_choice = models.CharField('Выбор альтернативы', max_length=1, blank=True, choices=[('a', 'A'), ('b', 'Б')])

    class Meta:
        verbose_name = 'Ответ'
        verbose_name_plural = 'Ответы'

    def __str__(self):
        return f'{self.session} → {self.question.text[:50]}'
