from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.analysis.models import CoverLetter, Analysis
from tasks.analysis_tasks import generate_cover_letter_task


@login_required
def generate_view(request, analysis_id):
    analysis = get_object_or_404(Analysis, id=analysis_id, user=request.user)
    cover_letter = CoverLetter.objects.filter(analysis=analysis).first()

    if request.method == 'POST' and not cover_letter:
        tone = request.POST.get('tone', 'professional')
        generate_cover_letter_task.delay(str(analysis.id), tone)
        messages.success(request, 'Cover letter generation started!')
        return render(request, 'cover_letter/generating.html', {'analysis': analysis})

    return render(request, 'cover_letter/view.html', {
        'analysis': analysis,
        'cover_letter': cover_letter,
    })


@login_required
def list_view(request):
    cover_letters = CoverLetter.objects.filter(user=request.user).select_related(
        'analysis', 'resume', 'job_description'
    )
    return render(request, 'cover_letter/list.html', {'cover_letters': cover_letters})
