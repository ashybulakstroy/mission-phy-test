from collections import defaultdict

from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now

from core.models import Trait
from reports.models import Result

from .models import Answer, AnswerOption, Question, QuestionAlternative, Test, TestSession


def test_list(request):
    tests = Test.objects.filter(is_published=True)
    return render(request, 'tests_app/test_list.html', {'tests': tests})


def test_detail(request, slug):
    test = get_object_or_404(Test, slug=slug, is_published=True)
    return render(request, 'tests_app/test_detail.html', {'test': test})


def test_start(request, slug):
    test = get_object_or_404(Test, slug=slug, is_published=True)
    user = request.user if request.user.is_authenticated else None
    session = TestSession.objects.create(user=user, test=test)
    return redirect('test_question', session_id=session.id, q_index=0)


def test_question(request, session_id, q_index):
    session = get_object_or_404(TestSession, id=session_id, status='in_progress')
    questions = list(session.test.questions.prefetch_related('options').order_by('-simplicity_score', 'order'))
    total = len(questions)

    if q_index >= total:
        return redirect('test_result', session_id=session.id)

    question = questions[q_index]

    if request.method == 'POST':
        time_spent_str = request.POST.get('time_spent', '0')
        try:
            time_spent = int(time_spent_str)
        except (ValueError, TypeError):
            time_spent = 0

        answer_type = request.POST.get('answer_type', 'option')

        if answer_type == 'custom':
            Answer.objects.create(
                session=session, question=question,
                text_value=request.POST.get('custom_answer', ''),
                time_spent=time_spent,
            )
        elif answer_type == 'alternative':
            alt_id = request.POST.get('alternative_id')
            alt_choice = request.POST.get('alt_choice', '')
            alt = get_object_or_404(QuestionAlternative, id=alt_id, question=question)
            Answer.objects.create(
                session=session, question=question,
                text_value=request.POST.get('static_alt_display', ''),
                time_spent=time_spent,
                used_alternative=alt, alternative_choice=alt_choice,
            )
        elif question.question_type == 'text':
            Answer.objects.create(
                session=session, question=question,
                text_value=request.POST.get('text_answer', ''),
                time_spent=time_spent,
            )
        else:
            option_ids = request.POST.getlist('option')
            for oid in option_ids:
                option = get_object_or_404(AnswerOption, id=oid, question=question)
                Answer.objects.create(
                    session=session, question=question, option=option,
                    time_spent=time_spent,
                )
        return redirect('test_question', session_id=session.id, q_index=q_index + 1)

    alternatives = list(question.alternatives.all())
    return render(request, 'tests_app/test_question.html', {
        'session': session,
        'question': question,
        'alternatives': alternatives,
        'q_index': q_index,
        'total': total,
        'progress': int((q_index / total) * 100) if total else 0,
    })


RECOMMENDATIONS = {
    'priroda': {
        'title': 'Человек-природа',
        'desc': 'Вам интересна работа с живыми организмами, растениями и животными.',
        'professions': 'агроном, ветеринар, биолог, эколог, ландшафтный дизайнер, зоотехник, лесничий, кинолог',
    },
    'tehnika': {
        'title': 'Человек-техника',
        'desc': 'Вам нравится работать с техникой, механизмами, приборами.',
        'professions': 'инженер, механик, водитель, технолог, строитель, сварщик, электрик, программист',
    },
    'chelovek': {
        'title': 'Человек-человек',
        'desc': 'Вам подходит работа, связанная с общением и помощью людям.',
        'professions': 'учитель, врач, психолог, менеджер, продавец, журналист, юрист, социальный работник',
    },
    'znak': {
        'title': 'Человек-знаковая система',
        'desc': 'Вам близка работа с цифрами, текстами, схемами и документами.',
        'professions': 'бухгалтер, экономист, аналитик, программист, редактор, переводчик, нотариус, статистик',
    },
    'hudozh': {
        'title': 'Человек-художественный образ',
        'desc': 'У вас творческие наклонности — работа в сфере искусства и культуры.',
        'professions': 'художник, дизайнер, актёр, музыкант, писатель, архитектор, фотограф, режиссёр',
    },
}


def _get_trait_slug_from_answer(answer):
    if answer.used_alternative_id:
        if answer.alternative_choice == 'a':
            return answer.used_alternative.trait_a.slug
        elif answer.alternative_choice == 'b':
            return answer.used_alternative.trait_b.slug
    if answer.option_id:
        traits = list(answer.option.traits.all())
        if traits:
            return traits[0].slug
    if answer.custom_trait_id:
        return answer.custom_trait.slug
    return None


def test_result(request, session_id):
    session = get_object_or_404(TestSession, id=session_id)
    if session.status == 'in_progress':
        session.status = 'completed'
        session.completed_at = now()
        session.save()

    for answer in session.answers.select_related('question', 'option', 'custom_trait').prefetch_related('option__traits'):
        q = answer.question
        new_score = max(1.0, min(10.0, 10.0 - answer.time_spent / 3.0))
        if q.response_count == 0:
            q.simplicity_score = new_score
        else:
            q.simplicity_score = round(
                (q.simplicity_score * q.response_count + new_score) / (q.response_count + 1), 2
            )
        q.response_count += 1
        q.save(update_fields=['simplicity_score', 'response_count'])

    scores = defaultdict(int)
    for answer in session.answers.prefetch_related('used_alternative').select_related('option', 'custom_trait'):
        slug = _get_trait_slug_from_answer(answer)
        if slug:
            scores[slug] += 1

    traits = Trait.objects.filter(slug__in=scores.keys())
    trait_data = []
    for trait in traits:
        trait_data.append({
            'trait': trait,
            'score': scores[trait.slug],
            'max': 8,
            'pct': int((scores[trait.slug] / 8) * 100),
        })
    trait_data.sort(key=lambda x: x['score'], reverse=True)

    top_type = trait_data[0]['trait'].slug if trait_data else None

    result, _ = Result.objects.get_or_create(session=session)
    result.scores = dict(scores)
    rec = RECOMMENDATIONS.get(top_type, {})
    result.summary = rec.get('desc', '')
    result.recommendations = rec.get('professions', '')
    result.save()

    for item in trait_data:
        item['rec'] = RECOMMENDATIONS.get(item['trait'].slug, {})

    return render(request, 'tests_app/test_result.html', {
        'session': session,
        'trait_data': trait_data,
    })
