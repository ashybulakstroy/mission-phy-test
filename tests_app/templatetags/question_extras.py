from django import template

register = template.Library()


@register.filter
def get_letter(value):
    LETTERS = 'АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЩЭЮЯ'
    try:
        return LETTERS[int(value) - 1]
    except (IndexError, ValueError, TypeError):
        return str(value)
