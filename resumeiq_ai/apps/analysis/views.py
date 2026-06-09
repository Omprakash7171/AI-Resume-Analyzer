from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.http import JsonResponse
from django.conf import settings
from apps.resumes.models import Resume
from apps.jobs.models import JobDescription
from .models import Analysis, AnalysisReport


@login_required
def new_analysis_view(request, resume_id=None, job_id=None):
    resumes = Resume.objects.filter(user=request.user, is_active=True, status='completed')
    jobs = JobDescription.objects.filter(user=request.user, is_active=True)

    selected_resume = None
    selected_job = None

    if resume_id:
        selected_resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    if job_id:
        selected_job = get_object_or_404(JobDescription, id=job_id, user=request.user)

    if request.method == 'POST':
        resume_id = request.POST.get('resume')
        job_id = request.POST.get('job')

        if not resume_id or not job_id:
            messages.error(request, _('Please select both a resume and a job description.'))
            return render(request, 'analysis/new.html', {
                'resumes': resumes, 'jobs': jobs,
                'selected_resume': selected_resume, 'selected_job': selected_job,
            })

        resume = get_object_or_404(Resume, id=resume_id, user=request.user)
        job = get_object_or_404(JobDescription, id=job_id, user=request.user)

        analysis = Analysis.objects.create(
            user=request.user,
            resume=resume,
            job_description=job,
        )

        from tasks.analysis_tasks import process_resume_analysis
        process_resume_analysis.delay(str(analysis.id))

        messages.success(request, _('Analysis started! You will be notified when it completes.'))
        return redirect('analysis:detail', analysis_id=analysis.id)

    return render(request, 'analysis/new.html', {
        'resumes': resumes, 'jobs': jobs,
        'selected_resume': selected_resume, 'selected_job': selected_job,
    })


@login_required
def analysis_detail_view(request, analysis_id):
    analysis = get_object_or_404(
        Analysis.objects.select_related('resume', 'job_description', 'report'),
        id=analysis_id, user=request.user,
    )
    return render(request, 'analysis/detail.html', {'analysis': analysis})


@login_required
def analysis_list_view(request):
    analyses = Analysis.objects.filter(user=request.user).select_related('resume', 'job_description')
    return render(request, 'analysis/list.html', {'analyses': analyses})


@login_required
def analysis_delete_view(request, analysis_id):
    analysis = get_object_or_404(Analysis, id=analysis_id, user=request.user)
    if request.method == 'POST':
        analysis.delete()
        messages.success(request, _('Analysis deleted.'))
        return redirect('analysis:list')
    return render(request, 'analysis/confirm_delete.html', {'analysis': analysis})


@login_required
def compare_view(request):
    analyses = Analysis.objects.filter(
        user=request.user, status='completed'
    ).select_related('resume', 'job_description')[:5]
    return render(request, 'analysis/compare.html', {'analyses': analyses})


def shared_report_view(request, share_token):
    analysis = get_object_or_404(
        Analysis.objects.select_related('user', 'resume', 'job_description', 'report'),
        share_token=share_token,
    )
    return render(request, 'analysis/shared_report.html', {'analysis': analysis})


@login_required
def report_pdf_view(request, analysis_id):
    import io
    from django.http import FileResponse

    analysis = get_object_or_404(Analysis, id=analysis_id, user=request.user)
    report, created = AnalysisReport.objects.get_or_create(analysis=analysis)

    try:
        from weasyprint import HTML
    except (ImportError, OSError):
        messages.error(
            request,
            _('PDF generation is not available on this system. '
              'Install WeasyPrint with GTK libraries, or use a different export method.'),
        )
        return redirect('analysis:detail', analysis_id=analysis.id)

    try:
        html_content = render(request, 'analysis/pdf_report.html', {'analysis': analysis}).content
        pdf_buffer = io.BytesIO()
        HTML(string=html_content.decode()).write_pdf(pdf_buffer)
        pdf_buffer.seek(0)

        report.is_downloaded = True
        report.download_count += 1
        report.save()

        return FileResponse(
            pdf_buffer,
            as_attachment=True,
            filename=f'resumeiq_report_{analysis.id}.pdf',
            content_type='application/pdf',
        )
    except OSError as e:
        if 'libgobject' in str(e):
            messages.error(
                request,
                _('PDF generation requires GTK libraries on Windows. '
                  'Download from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer'),
            )
        else:
            messages.error(request, _(f'PDF generation failed: {e}'))
        return redirect('analysis:detail', analysis_id=analysis.id)
