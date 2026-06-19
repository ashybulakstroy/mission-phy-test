from django.db import models


class Result(models.Model):
    session = models.OneToOneField('tests_app.TestSession', on_delete=models.CASCADE, related_name='result', verbose_name='Сессия')
    scores = models.JSONField('Баллы по шкалам', default=dict)
    summary = models.TextField('Краткий вывод', blank=True)
    details = models.TextField('Подробное описание', blank=True)
    recommendations = models.TextField('Рекомендации', blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Результат'
        verbose_name_plural = 'Результаты'

    def __str__(self):
        return f'Результат {self.session}'
