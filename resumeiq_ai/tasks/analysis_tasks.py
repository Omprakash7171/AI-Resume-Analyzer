import logging
import time
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=10)
def process_resume_analysis(self, analysis_id: str):
    from apps.analysis.models import Analysis
    from apps.analysis.ai_engine.factory import AIProviderFactory
    from apps.analysis.scoring import ATSScorer
    from apps.analysis.utils import update_analysis_progress

    try:
        analysis = Analysis.objects.select_related(
            'resume', 'job_description'
        ).get(id=analysis_id)

        analysis.status = 'processing'
        analysis.save(update_fields=['status'])
        update_analysis_progress(analysis, 10)

        provider = AIProviderFactory.get_provider()
        resume_text = analysis.resume.raw_text
        job_text = analysis.job_description.raw_text

        update_analysis_progress(analysis, 20)

        start_time = time.time()
        ai_result = provider.analyze_resume(resume_text, job_text)
        processing_time = time.time() - start_time

        update_analysis_progress(analysis, 60)

        scored = ATSScorer.calculate_score(ai_result)

        update_analysis_progress(analysis, 80)

        analysis.ats_score = scored['ats_score']
        analysis.match_percentage = scored['match_percentage']
        analysis.interview_readiness = scored['interview_readiness']
        analysis.recruiter_recommendation = scored['recruiter_recommendation']
        analysis.skills_match_score = scored['skills_match_score']
        analysis.experience_match_score = scored['experience_match_score']
        analysis.keyword_match_score = scored['keyword_match_score']
        analysis.education_match_score = scored['education_match_score']
        analysis.resume_quality_score = scored['resume_quality_score']
        analysis.matched_skills = ai_result.get('matched_skills', [])
        analysis.missing_skills = ai_result.get('missing_skills', [])
        analysis.matched_keywords = ai_result.get('matched_keywords', [])
        analysis.missing_keywords = ai_result.get('missing_keywords', [])
        analysis.strengths = ai_result.get('strengths', [])
        analysis.weaknesses = ai_result.get('weaknesses', [])
        analysis.suggestions = ai_result.get('suggestions', [])
        analysis.keyword_suggestions = ai_result.get('keyword_suggestions', [])
        analysis.detailed_analysis = ai_result.get('detailed_analysis', {})
        analysis.ai_model_used = provider.model if hasattr(provider, 'model') else settings.AI_MODEL
        analysis.tokens_used = len(resume_text) + len(job_text)
        analysis.processing_time = processing_time
        analysis.status = 'completed'
        analysis.progress = 100
        analysis.save()

        update_analysis_progress(analysis, 100)

        analysis.user.increment_analysis_count()
        analysis.resume.analysis_count += 1
        analysis.resume.save(update_fields=['analysis_count'])

        _create_notification(analysis)
        _create_activity(analysis)

        try:
            _generate_report(analysis, scored, ai_result)
        except Exception as e:
            logger.error(f'Report generation error: {e}')

        logger.info(f'Analysis {analysis_id} completed successfully')

    except Analysis.DoesNotExist:
        logger.error(f'Analysis {analysis_id} not found')
    except Exception as e:
        logger.error(f'Analysis {analysis_id} failed: {str(e)}')
        try:
            analysis = Analysis.objects.get(id=analysis_id)
            analysis.status = 'failed'
            analysis.error_message = str(e)
            analysis.save(update_fields=['status', 'error_message'])
        except Exception:
            pass
        raise self.retry(exc=e)


def _create_notification(analysis):
    from apps.notifications.models import Notification
    message = f'Your resume analysis for {analysis.job_description.title} is ready!'
    if analysis.job_description.company:
        message = f'Your resume analysis for {analysis.job_description.title} at {analysis.job_description.company} is ready!'
    Notification.objects.create(
        user=analysis.user,
        type='analysis_complete',
        title='Analysis Complete',
        message=message,
        priority='high' if analysis.ats_score and analysis.ats_score >= 75 else 'medium',
        icon='check-circle',
        link=f'/analysis/{analysis.id}/',
    )


def _create_activity(analysis):
    from apps.dashboard.models import UserActivity
    UserActivity.objects.create(
        user=analysis.user,
        activity_type='analyze',
        description=f'Analyzed resume for {analysis.job_description.title}',
        metadata={'analysis_id': str(analysis.id), 'score': analysis.ats_score},
    )


def _generate_report(analysis, scored, ai_result):
    from apps.analysis.models import AnalysisReport
    report_data = {
        'ats_score': analysis.ats_score,
        'match_percentage': analysis.match_percentage,
        'interview_readiness': analysis.interview_readiness,
        'recruiter_recommendation': analysis.recruiter_recommendation,
        'score_breakdown': scored.get('score_breakdown', {}),
        'matched_skills': analysis.matched_skills,
        'missing_skills': analysis.missing_skills,
        'matched_keywords': analysis.matched_keywords,
        'missing_keywords': analysis.missing_keywords,
        'strengths': analysis.strengths,
        'weaknesses': analysis.weaknesses,
        'suggestions': analysis.suggestions,
        'keyword_suggestions': analysis.keyword_suggestions,
        'detailed_analysis': analysis.detailed_analysis,
        'resume_title': analysis.resume.title,
        'job_title': analysis.job_description.title,
        'job_company': analysis.job_description.company,
        'generated_at': timezone.now().isoformat(),
    }
    AnalysisReport.objects.create(
        analysis=analysis,
        report_data=report_data,
    )


@shared_task
def generate_cover_letter_task(analysis_id: str, tone: str = 'professional'):
    from apps.analysis.models import Analysis, CoverLetter
    from apps.analysis.ai_engine.factory import AIProviderFactory

    try:
        analysis = Analysis.objects.select_related('resume', 'job_description').get(id=analysis_id)
        provider = AIProviderFactory.get_provider()
        content = provider.generate_cover_letter(
            analysis.resume.raw_text,
            analysis.job_description.raw_text,
            tone,
        )
        CoverLetter.objects.create(
            user=analysis.user,
            analysis=analysis,
            resume=analysis.resume,
            job_description=analysis.job_description,
            content=content,
            tone=tone,
            word_count=len(content.split()),
            is_generated=True,
        )
        return content
    except Exception as e:
        logger.error(f'Cover letter generation failed: {e}')
        raise


@shared_task
def generate_interview_questions_task(analysis_id: str):
    from apps.analysis.models import Analysis, InterviewQuestion
    from apps.analysis.ai_engine.factory import AIProviderFactory

    try:
        analysis = Analysis.objects.select_related('resume', 'job_description').get(id=analysis_id)
        provider = AIProviderFactory.get_provider()
        questions = provider.generate_interview_questions(
            analysis.resume.raw_text,
            analysis.job_description.raw_text,
        )
        for q in questions:
            InterviewQuestion.objects.create(
                user=analysis.user,
                analysis=analysis,
                question=q.get('question', ''),
                answer_tips=q.get('answer_tips', ''),
                category=q.get('category', 'general'),
                difficulty=q.get('difficulty', 'medium'),
            )
        return questions
    except Exception as e:
        logger.error(f'Interview questions generation failed: {e}')
        raise


@shared_task
def send_email_notification(notification_id: str):
    from apps.notifications.models import EmailNotification
    from django.core.mail import send_mail
    from django.conf import settings

    try:
        notification = EmailNotification.objects.get(id=notification_id)
        send_mail(
            subject=notification.subject,
            message=notification.body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.user.email],
            fail_silently=False,
        )
        notification.is_sent = True
        notification.sent_at = timezone.now()
        notification.save(update_fields=['is_sent', 'sent_at'])
    except Exception as e:
        logger.error(f'Email send failed: {e}')
