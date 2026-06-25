from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from community.llm import generate_quiz
from django.contrib import messages

# DRF imports
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


@login_required
def index(request):
    """퀴즈 화면 - 새로운 퀴즈 생성"""
    quiz_data = generate_quiz()
    if not quiz_data:
        messages.error(request, "퀴즈를 불러오는 데 실패했습니다. 잠시 후 다시 시도해 주세요.")
        return redirect('community:asset_list')
    
    # 정답 인덱스를 세션에 저장하여 검증 시 사용
    request.session['quiz_answer'] = quiz_data['answer_index']
    request.session['quiz_explanation'] = quiz_data['explanation']
    
    context = {
        'quiz': quiz_data
    }
    return render(request, 'quiz/index.html', context)

@login_required
@require_http_methods(["POST"])
def check_answer(request):
    """퀴즈 정답 확인 및 포인트 지급"""
    user_answer = int(request.POST.get('answer', -1))
    correct_answer = request.session.get('quiz_answer')
    explanation = request.session.get('quiz_explanation', '')
    
    is_correct = (user_answer == correct_answer)
    
    if is_correct:
        user = request.user
        user.points += 10
        user.update_level()
        messages.success(request, f"정답입니다! 10포인트를 획득했습니다. (현재 포인트: {user.points})")
    else:
        messages.error(request, "아쉽게도 틀렸습니다. 다시 도전해 보세요!")
        
    context = {
        'is_correct': is_correct,
        'explanation': explanation,
        'correct_answer_text': request.POST.get('correct_text', '')
    }
    return render(request, 'quiz/result.html', context)


# --- API Views for Vue.js Frontend ---

from graph.models import UserKnowledge
from .models import QuizQuestion, QuizAttempt


def _serialize_quiz(question):
    options = list(question.options.order_by('order'))
    return {
        'id': question.id,
        'question': question.question,
        'options': [opt.content for opt in options],
        'category': question.category,
        'type': question.type,
        'level': question.level,
    }


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_quiz_generate(request):
    """DB 문제 은행(600문항)에서 무작위로 한 문항을 출제"""
    question = QuizQuestion.objects.order_by('?').first()
    if not question:
        return Response({"error": "퀴즈 문제가 없습니다."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # 검증 시 사용할 문항 id만 세션에 저장 (정답 자체는 서버에서만 들고 있음)
    request.session['quiz_question_id'] = question.id

    return Response(_serialize_quiz(question))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_quiz_check(request):
    """퀴즈 정답 확인, 풀이 이력(QuizAttempt) 기록, 지식 그래프 업데이트"""
    user_answer = request.data.get('answer')
    if user_answer is None:
        return Response({"error": "Answer is required"}, status=status.HTTP_400_BAD_REQUEST)

    question_id = request.session.get('quiz_question_id')
    if question_id is None:
        return Response({"error": "No active quiz session"}, status=status.HTTP_400_BAD_REQUEST)

    # 같은 문항에 대한 중복 채점(포인트 재적립)을 막기 위해 검증에 사용한 즉시 세션에서 제거한다.
    del request.session['quiz_question_id']

    try:
        question = QuizQuestion.objects.get(id=question_id)
    except QuizQuestion.DoesNotExist:
        return Response({"error": "Quiz question not found"}, status=status.HTTP_404_NOT_FOUND)

    options = list(question.options.order_by('order'))
    user_answer = int(user_answer)
    if user_answer < 0 or user_answer >= len(options):
        return Response({"error": "Invalid answer index"}, status=status.HTTP_400_BAD_REQUEST)

    selected_option = options[user_answer]
    is_correct = selected_option.is_correct

    QuizAttempt.objects.create(
        user=request.user,
        question=question,
        selected_option=selected_option,
        is_correct=is_correct,
    )

    # 지식 그래프 업데이트 (문항에 연결된 약점 개념 기준)
    if question.concept:
        knowledge, _ = UserKnowledge.objects.get_or_create(user=request.user, concept=question.concept)
        knowledge.update_mastery(is_correct)

    if is_correct:
        user = request.user
        user.points += 10
        user.update_level()
        message = "정답입니다! 10포인트를 획득했습니다."
    else:
        message = "아쉽게도 틀렸습니다. 해설을 읽어보세요!"

    return Response({
        "is_correct": is_correct,
        "explanation": question.explanation,
        "message": message,
        "points": request.user.points,
        "level": request.user.level,
        "knowledge_score": request.user.knowledge_score
    })
