from rest_framework import generics, status, views
from rest_framework.response import Response
from apps.analysis.models import CoverLetter, Analysis
from tasks.analysis_tasks import generate_cover_letter_task
from .serializers import CoverLetterSerializer


class CoverLetterGenerateView(views.APIView):
    def post(self, request, analysis_id):
        analysis = generics.get_object_or_404(Analysis, id=analysis_id, user=request.user)
        tone = request.data.get('tone', 'professional')
        task = generate_cover_letter_task.delay(str(analysis.id), tone)
        return Response({'task_id': task.id}, status=status.HTTP_202_ACCEPTED)


class CoverLetterListView(generics.ListAPIView):
    serializer_class = CoverLetterSerializer

    def get_queryset(self):
        return CoverLetter.objects.filter(user=self.request.user)
