from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.analysis.models import InterviewQuestion, Analysis
from tasks.analysis_tasks import generate_interview_questions_task


@login_required
def generate_view(request, analysis_id):
    analysis = get_object_or_404(Analysis, id=analysis_id, user=request.user)
    questions = InterviewQuestion.objects.filter(analysis=analysis)

    if request.method == 'POST' and not questions.exists():
        generate_interview_questions_task.delay(str(analysis.id))
        messages.success(request, 'Interview questions generation started!')
        return render(request, 'interview/generating.html', {'analysis': analysis})

    return render(request, 'interview/view.html', {
        'analysis': analysis,
        'questions': questions,
    })


@login_required
def list_view(request):
    questions = InterviewQuestion.objects.filter(user=request.user).select_related('analysis')
    return render(request, 'interview/list.html', {'questions': questions})
