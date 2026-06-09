import time
import json
from django.utils import timezone
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from .models import AuditLog


class AuditLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.user.is_authenticated and request.method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            action_map = {
                'POST': 'create',
                'PUT': 'update',
                'PATCH': 'update',
                'DELETE': 'delete',
            }
            path_parts = request.path.strip('/').split('/')
            entity_type = path_parts[0] if path_parts else 'unknown'

            if not request.path.startswith('/admin/'):
                AuditLog.objects.create(
                    user=request.user,
                    action=action_map.get(request.method, 'other'),
                    entity_type=entity_type,
                    description=f'{request.method} {request.path}',
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:255],
                    metadata={'path': request.path, 'method': request.method},
                )

        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class RateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not settings.RATE_LIMIT_ENABLED:
            return self.get_response(request)

        if request.user.is_authenticated:
            today = timezone.now().date()
            user = request.user

            if user.last_api_usage_date != today:
                user.api_usage_today = 0
                user.last_api_usage_date = today

            if user.api_usage_today >= settings.RATE_LIMIT_REQUESTS:
                return JsonResponse(
                    {'error': True, 'message': 'Rate limit exceeded. Try again later.'},
                    status=429,
                )

            if not request.path.startswith('/static/') and not request.path.startswith('/media/'):
                if request.path.startswith('/api/'):
                    user.api_usage_today += 1
                    user.save(update_fields=['api_usage_today', 'last_api_usage_date'])

        return self.get_response(request)


class PerformanceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)
        duration = time.time() - start_time

        if settings.DEBUG:
            response['X-Response-Time'] = f'{duration:.3f}s'

        return response
