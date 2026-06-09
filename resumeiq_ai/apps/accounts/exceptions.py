from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        custom_data = {
            'error': True,
            'status_code': response.status_code,
            'message': str(exc.detail) if hasattr(exc, 'detail') else str(exc),
        }

        if isinstance(response.data, dict):
            errors = {}
            for field, messages in response.data.items():
                if isinstance(messages, list):
                    errors[field] = [str(m) for m in messages]
                else:
                    errors[field] = str(messages)
            custom_data['errors'] = errors

        response.data = custom_data

    return response


class ServiceUnavailable(Exception):
    pass


class AIAnalysisError(Exception):
    pass


class FileProcessingError(Exception):
    pass


class InvalidFileFormat(Exception):
    pass


class QuotaExceeded(Exception):
    pass
