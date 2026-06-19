from django.db import migrations


ALTERNATIVES = [
    (1, 'Работать в саду, сажать и поливать растения', 'priroda',
        'Чинить сломанные электроприборы, паять платы', 'tehnika'),
    (2, 'Выслушивать людей, давать советы, поддерживать', 'chelovek',
        'Сортировать документы, вести учёт, заполнять отчёты', 'znak'),
    (3, 'Рисовать или фотографировать природу', 'hudozh',
        'Работать в питомнике, сажать деревья', 'priroda'),
    (4, 'Собирать конструктор, работать на станке', 'tehnika',
        'Работать в магазине, общаться с покупателями, помогать с выбором', 'chelovek'),
    (5, 'Решать математические задачи, считать в уме', 'znak',
        'Писать рассказы, придумывать сюжеты, рифмовать', 'hudozh'),
    (6, 'Кормить и убирать за животными, гулять с ними', 'priroda',
        'Подтягивать отстающих одноклассников, объяснять материал', 'chelovek'),
    (7, 'Разукрашивать раскраски, подбирать цвета', 'hudozh',
        'Разбираться в устройстве мотоцикла или автомобиля', 'tehnika'),
    (8, 'Проводить опросы, брать интервью у людей', 'chelovek',
        'Рисовать плакаты, оформлять стенгазеты, делать афиши', 'hudozh'),
    (9, 'Заменять прокладку в кране, чинить стул', 'tehnika',
        'Проверять диктанты, исправлять ошибки красной ручкой', 'znak'),
    (10, 'Ухаживать за больной кошкой, делать уколы животным', 'priroda',
        'Работать с таблицами в Excel, строить графики', 'znak'),
    (11, 'Ухаживать за комнатными растениями, поливать и пересаживать', 'priroda',
        'Мастерить скворечники, ремонтировать мебель, собирать стеллажи', 'tehnika'),
    (12, 'Мирить поссорившихся друзей, находить компромисс', 'chelovek',
        'Читать чертежи и схемы, разбираться в условных обозначениях', 'znak'),
    (13, 'Танцевать, петь, играть на музыкальных инструментах', 'hudozh',
        'Работать с микроскопом, готовить препараты для опытов', 'priroda'),
    (14, 'Ремонтировать тонометры, настраивать оборудование в больнице', 'tehnika',
        'Ухаживать за больными, приносить лекарства, менять повязки', 'chelovek'),
    (15, 'Работать с архивами, систематизировать данные', 'znak',
        'Придумывать дизайн одежды, интерьеров, логотипов', 'hudozh'),
    (16, 'Изучать плесень, выращивать культуры бактерий', 'priroda',
        'Консультировать пациентов, расспрашивать о симптомах', 'chelovek'),
    (17, 'Участвовать в росписи стен, делать граффити', 'hudozh',
        'Собирать мебель по инструкции, работать отвёрткой', 'tehnika'),
    (18, 'Быть старостой класса, организовывать дежурство', 'chelovek',
        ' Читать стихи со сцены, участвовать в театральных постановках', 'hudozh'),
    (19, 'Вытачивать детали на станке, делать заготовки', 'tehnika',
        'Работать с картами, прокладывать маршруты, читать координаты', 'znak'),
    (20, 'Ухаживать за деревьями в парке, подрезать кусты', 'priroda',
        'Печатать тексты на клавиатуре, оформлять служебные записки', 'znak'),
]


def seed_alternatives(apps, schema_editor):
    Trait = apps.get_model('core', 'Trait')
    Question = apps.get_model('tests_app', 'Question')
    QuestionAlternative = apps.get_model('tests_app', 'QuestionAlternative')

    trait_map = {t.slug: t for t in Trait.objects.all()}

    for order, text_a, slug_a, text_b, slug_b in ALTERNATIVES:
        try:
            question = Question.objects.get(test__slug='ddo-klimova', order=order)
        except Question.DoesNotExist:
            continue

        QuestionAlternative.objects.create(
            question=question,
            text_a=text_a, trait_a=trait_map[slug_a],
            text_b=text_b, trait_b=trait_map[slug_b],
            order=1,
        )


def reverse_seed(apps, schema_editor):
    QuestionAlternative = apps.get_model('tests_app', 'QuestionAlternative')
    QuestionAlternative.objects.filter(
        question__test__slug='ddo-klimova',
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('tests_app', '0009_questionalternative_answer_used_alternative'),
    ]
    operations = [
        migrations.RunPython(seed_alternatives, reverse_seed),
    ]
