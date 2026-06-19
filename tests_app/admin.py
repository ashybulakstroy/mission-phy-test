from django.contrib import admin

from .models import Test, Question, AnswerOption, TestSession, Answer, QuestionAlternative


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 2


class QuestionInline(admin.TabularInline):
    model = Question
    show_change_link = True
    extra = 0


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_published', 'created_at')
    list_filter = ('is_published',)
    prepopulated_fields = {'slug': ('title',)}
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'question_type', 'order', 'is_required')
    list_filter = ('question_type', 'test')
    inlines = [AnswerOptionInline]


@admin.register(TestSession)
class TestSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'test', 'status', 'started_at')
    list_filter = ('status', 'test')


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('session', 'question', 'option')

@admin.register(QuestionAlternative)
class QuestionAlternativeAdmin(admin.ModelAdmin):
    list_display = ('question', 'text_a', 'text_b', 'order')
