# AGENTS.md — Mission Psy

Python project. Testing with pytest.

**Language: always answer in Russian.**

## Stack

- **Framework:** Django 6.0.6
- **Database:** SQLite (dev), планируется PostgreSQL
- **Frontend:** Django templates + Bootstrap 5 (CDN)
- **Auth:** Django auth + кастомная модель User с ролями

## Setup

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install "django>=6.0"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Commands

```bash
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py test
python manage.py shell
# Lint (not yet configured — aim for ruff)
# Typecheck (not yet configured — aim for mypy or pyright)
```

## Project

Универсальная веб-система тестирования и оценки человека. Модульная, расширяемая.

**Этап 1:** профориентация школьников 9–11 классов.

### Структура

```
config/              # настройки Django (settings, urls, wsgi)
core/                # ядро (Trait, Profile, ProfileTrait)
tests_app/           # тесты (Test, Question, AnswerOption, TestSession, Answer,
                     #   QuestionAlternative)
users/               # пользователи (User с role: student/candidate/admin)
reports/             # результаты (Result)
templates/
  base.html         # главный шаблон (Bootstrap 5 CDN)
  tests_app/        # шаблоны тестов
knowledge/          # исследования и заметки
static/             # CSS/JS (пусто)
```

### Сущности ядра

- **User** — пользователь (роль student/candidate/admin, отчество, телефон)
- **Trait** — качество/параметр оценки (slug, name, description)
- **Profile** — профиль требований (M2M к Trait через ProfileTrait с весами, min/max)
- **Test** — тест (название, цель, аудитория, возраст)
- **Question** — вопрос (текст, тип, порядок, alternative_text, simplicity_score)
- **AnswerOption** — вариант ответа (текст, значение, порядок, M2M к Trait)
- **QuestionAlternative** — альтернативная пара вопросов (текст А, текст Б, trait_a, trait_b)
- **TestSession** — сессия теста (user, test, статус, время)
- **Answer** — ответ (option или text_value, time_spent, used_alternative, custom_trait)
- **Result** — результат (scores JSON, summary, details, recommendations)

### Маршруты

| URL | Описание |
|-----|----------|
| `/` | Список тестов (с кнопками Подробнее / Начать) |
| `/admin/` | Админка Django |
| `/test/<slug>/` | Детали теста |
| `/test/<slug>/start/` | Начать тест |
| `/session/<id>/question/<n>/` | Вопрос (с альтернативами и своим ответом) |
| `/session/<id>/result/` | Результат (шкалы + рекомендации) |

### Реализованные тесты

#### ДДО Е.А. Климова (slug: `ddo-klimova`)
- 20 пар принудительного выбора
- 5 шкал: Природа, Техника, Человек, Знак, Художник
- Альтернативные вопросы (20 шт.) — кнопка «Вопрос не понял»
- Свой вариант ответа (свободное текстовое поле)
- Измерение времени ответа (поле `time_spent` в Answer)
- Рейтинг понятности вопроса (`simplicity_score`) — пересчёт после каждого теста
- Сортировка вопросов от понятных к сложным
- Расчёт баллов максимум 8 на шкалу
- Рекомендации профессий по ведущему типу
- Сид через миграции: `0003_seed_ddo_klimov`, `0006_seed_alternative_text`, `0010_seed_alternatives`

### Архитектурные требования

- Ядро (`core`) не должно зависеть от конкретного модуля
- Новый модуль = новая конфигурация (вопросы, шкалы, профили, тексты)
- Результаты сохраняются для сравнения во времени
- Один сайт: кандидат выбирает тест → проходит → получает результат
- Адаптивная вёрстка (мобильные + десктоп, Bootstrap 5)

### Миграции (хронология)

| # | Файл | Что делает |
|---|------|-----------|
| 0001–0002 | initial | Создание всех таблиц |
| 0003 | seed_ddo_klimov | Сид ДДО Климова (20 вопросов, 40 option, 5 trait) |
| 0004 | answer_time_spent | Поле time_spent в Answer |
| 0005 | custom_trait + alternative_text | Поля custom_trait и alternative_text |
| 0006 | seed_alternative_text | Альтернативные формулировки (заменено на 0010) |
| 0007 | simplicity_score | Поля simplicity_score и response_count |
| 0008 | fix_question_texts | Исправление текстов вопросов |
| 0009 | QuestionAlternative + used_alternative | Модель альтернатив |
| 0010 | seed_alternatives | Сид 20 альтернативных пар (по 1 паре) |
| 0011 | more_alternatives | Добавлено ещё 3 альтернативы на вопрос (итого 4×20 = 80) |
| 0012 | answer_alternative_choice_questionalternative_theme_and_more | Поле theme в QuestionAlternative (8 тем) + поле alternative_choice в Answer |
| 0013 | add_themes_and_alternatives | Проставлены темы для 80 существующих альтернатив + добавлены 4 новых на вопрос (итого 8×20 = 160) |
| 0014 | modern_alternatives | Ещё 4 современных темы на вопрос (Digital/IT, Медиа/Блогинг, Стартапы/Бизнес, Экология/ESG) — итого 12×20 = 240 |

## Pending decisions

- Lint/typecheck stack (ruff, mypy/pyright)
- pytest не установлен — для тестов использовать `python manage.py test`
