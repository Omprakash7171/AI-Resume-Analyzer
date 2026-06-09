from rest_framework import generics, status, views
from rest_framework.response import Response
from apps.analysis.models import InterviewQuestion, Analysis
from tasks.analysis_tasks import generate_interview_questions_task
from apps.analysis.api.serializers import InterviewQuestionSerializer


class InterviewQuestionGenerateView(views.APIView):
    def post(self, request, analysis_id):
        analysis = generics.get_object_or_404(Analysis, id=analysis_id, user=request.user)
        task = generate_interview_questions_task.delay(str(analysis.id))
        return Response({'task_id': task.id}, status=status.HTTP_202_ACCEPTED)


class InterviewQuestionListView(generics.ListAPIView):
    serializer_class = InterviewQuestionSerializer

    def get_queryset(self):
        return InterviewQuestion.objects.filter(user=self.request.user)
