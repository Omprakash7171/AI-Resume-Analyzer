from django.db import transaction


def update_analysis_progress(analysis, progress: int):
    from .models import Analysis
    Analysis.objects.filter(id=analysis.id).update(progress=progress)
