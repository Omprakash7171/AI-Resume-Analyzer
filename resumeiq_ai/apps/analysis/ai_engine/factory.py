from django.conf import settings
from .base import BaseAIProvider


class AIProviderFactory:
    _instances = {}

    @classmethod
    def get_provider(cls) -> BaseAIProvider:
        provider_name = settings.AI_PROVIDER

        if provider_name not in cls._instances:
            if provider_name == 'openai':
                from .openai_provider import OpenAIProvider
                cls._instances[provider_name] = OpenAIProvider()
            elif provider_name == 'gemini':
                from .gemini_provider import GeminiProvider
                cls._instances[provider_name] = GeminiProvider()
            elif provider_name == 'mock':
                from .mock_provider import MockAIProvider
                cls._instances[provider_name] = MockAIProvider()
            else:
                raise ValueError(f'Unknown AI provider: {provider_name}')

        return cls._instances[provider_name]
