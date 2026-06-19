from django.db import models


class Trait(models.Model):
    name = models.CharField('Название', max_length=100)
    slug = models.SlugField('Ключ', unique=True)
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Качество'
        verbose_name_plural = 'Качества'

    def __str__(self):
        return self.name


class Profile(models.Model):
    name = models.CharField('Название', max_length=200)
    slug = models.SlugField('Ключ', unique=True)
    description = models.TextField('Описание', blank=True)
    traits = models.ManyToManyField(Trait, through='ProfileTrait')

    class Meta:
        verbose_name = 'Профиль требований'
        verbose_name_plural = 'Профили требований'

    def __str__(self):
        return self.name


class ProfileTrait(models.Model):
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, verbose_name='Профиль')
    trait = models.ForeignKey(Trait, on_delete=models.CASCADE, verbose_name='Качество')
    weight = models.FloatField('Вес', default=1.0)
    min_value = models.FloatField('Минимум', blank=True, null=True)
    max_value = models.FloatField('Максимум', blank=True, null=True)
    is_required = models.BooleanField('Обязательное', default=False)

    class Meta:
        verbose_name = 'Качество профиля'
        verbose_name_plural = 'Качества профиля'

    def __str__(self):
        return f'{self.profile} → {self.trait}'
