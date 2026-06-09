from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from .models import JobDescription


@login_required
def create_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', '')
        company = request.POST.get('company', '')
        location = request.POST.get('location', '')
        raw_text = request.POST.get('raw_text', '')

        if not title or not raw_text:
            messages.error(request, _('Job title and description are required.'))
            return render(request, 'jobs/create.html')

        job = JobDescription.objects.create(
            user=request.user,
            title=title,
            company=company,
            location=location,
            raw_text=raw_text,
        )
        messages.success(request, _('Job description saved.'))
        return redirect('analysis:new_with_job', job_id=job.id)

    return render(request, 'jobs/create.html')


@login_required
def list_view(request):
    jobs = JobDescription.objects.filter(user=request.user, is_active=True)
    return render(request, 'jobs/list.html', {'jobs': jobs})


@login_required
def detail_view(request, job_id):
    job = get_object_or_404(JobDescription, id=job_id, user=request.user)
    return render(request, 'jobs/detail.html', {'job': job})
