import hashlib
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from .models import Resume
from .parser import ResumeParser


@login_required
def upload_view(request):
    if request.method == 'POST':
        title = request.POST.get('title', 'Untitled Resume')
        file = request.FILES.get('file')

        if not file:
            messages.error(request, _('Please select a file to upload.'))
            return render(request, 'resumes/upload.html')

        if file.size > settings.MAX_RESUME_FILE_SIZE:
            messages.error(request, _('File size exceeds 10MB limit.'))
            return render(request, 'resumes/upload.html')

        ext = os.path.splitext(file.name)[1].lower()
        if ext not in settings.ALLOWED_RESUME_EXTENSIONS:
            messages.error(request, _('Only PDF, DOCX, and DOC files are allowed.'))
            return render(request, 'resumes/upload.html')

        resume = Resume(
            user=request.user,
            title=title,
            file=file,
            file_format=ext.replace('.', ''),
            file_size=file.size,
        )

        file_content = file.read()
        resume.file_hash = hashlib.sha256(file_content).hexdigest()
        file.seek(0)

        resume.save()

        temp_path = resume.file.path
        raw_text = ResumeParser.parse(temp_path)
        if raw_text:
            resume.raw_text = raw_text
            resume.word_count = len(raw_text.split())
            resume.page_count = ResumeParser.estimate_page_count(raw_text)

            contact_info = ResumeParser.extract_contact_info(raw_text)
            resume.parsed_data = contact_info
            resume.status = 'completed'
        else:
            resume.status = 'failed'
            resume.error_message = _('Could not extract text from the file.')

        resume.save()

        if resume.status == 'completed':
            messages.success(request, _('Resume uploaded and parsed successfully!'))
            return redirect('analysis:new_with_resume', resume_id=resume.id)
        else:
            messages.warning(request, _('File uploaded but text extraction had issues.'))

        return redirect('resumes:detail', resume_id=resume.id)

    return render(request, 'resumes/upload.html')


@login_required
def list_view(request):
    resumes = Resume.objects.filter(user=request.user, is_active=True)
    return render(request, 'resumes/list.html', {'resumes': resumes})


@login_required
def detail_view(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    return render(request, 'resumes/detail.html', {'resume': resume})


@login_required
def delete_view(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    if request.method == 'POST':
        resume.is_active = False
        resume.save()
        messages.success(request, _('Resume deleted successfully.'))
        return redirect('resumes:list')
    return render(request, 'resumes/confirm_delete.html', {'resume': resume})
