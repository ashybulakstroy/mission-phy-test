from django.db import migrations


def fix_question_texts(apps, schema_editor):
    Question = apps.get_model('tests_app', 'Question')
    Question.objects.filter(test__slug='ddo-klimova').update(
        text='Какой из двух вариантов вам ближе?'
    )


def reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ('tests_app', '0007_question_response_count_question_simplicity_score'),
    ]
    operations = [
        migrations.RunPython(fix_question_texts, reverse),
    ]
