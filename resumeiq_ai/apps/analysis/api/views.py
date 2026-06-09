from rest_framework import status, generics, views
from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.shortcuts import get_object_or_404
from ..models import Analysis, AnalysisReport, CoverLetter, InterviewQuestion
from apps.resumes.models import Resume
from apps.jobs.models import JobDescription
from .serializers import (
    AnalysisListSerializer, AnalysisDetailSerializer,
    AnalysisReportSerializer, CoverLetterSerializer,
    InterviewQuestionSerializer, AnalysisCreateSerializer,
)
from tasks.analysis_tasks import process_resume_analysis, generate_cover_letter_task, generate_interview_questions_task


class AnalysisCreateView(views.APIView):
    def post(self, request):
        serializer = AnalysisCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        resume = get_object_or_404(Resume, id=serializer.data['resume_id'], user=request.user)
        job = get_object_or_404(JobDescription, id=serializer.data['job_id'], user=request.user)

        analysis = Analysis.objects.create(
            user=request.user,
            resume=resume,
            job_description=job,
        )

        process_resume_analysis.delay(str(analysis.id))

        return Response(
            AnalysisListSerializer(analysis).data,
            status=status.HTTP_201_CREATED,
        )


class AnalysisListView(generics.ListAPIView):
    serializer_class = AnalysisListSerializer

    def get_queryset(self):
        qs = Analysis.objects.filter(user=self.request.user)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class AnalysisDetailView(generics.RetrieveAPIView):
    serializer_class = AnalysisDetailSerializer

    def get_queryset(self):
        return Analysis.objects.filter(user=self.request.user)


class AnalysisReportView(generics.RetrieveAPIView):
    serializer_class = AnalysisReportSerializer

    def get_object(self):
        analysis = get_object_or_404(Analysis, id=self.kwargs['pk'], user=self.request.user)
        report, _ = AnalysisReport.objects.get_or_create(analysis=analysis)
        return report


@api_view(['POST'])
def generate_cover_letter(request, analysis_id):
    analysis = get_object_or_404(Analysis, id=analysis_id, user=request.user)
    tone = request.data.get('tone', 'professional')
    task = generate_cover_letter_task.delay(str(analysis.id), tone)
    return Response({'task_id': task.id, 'message': 'Cover letter generation started.'})


@api_view(['POST'])
def generate_interview_questions(request, analysis_id):
    analysis = get_object_or_404(Analysis, id=analysis_id, user=request.user)
    task = generate_interview_questions_task.delay(str(analysis.id))
    return Response({'task_id': task.id, 'message': 'Interview question generation started.'})


class CoverLetterListView(generics.ListAPIView):
    serializer_class = CoverLetterSerializer

    def get_queryset(self):
        return CoverLetter.objects.filter(user=self.request.user)


class InterviewQuestionListView(generics.ListAPIView):
    serializer_class = InterviewQuestionSerializer

    def get_queryset(self):
        return InterviewQuestion.objects.filter(user=self.request.user)
