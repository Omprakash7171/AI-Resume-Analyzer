from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseAIProvider(ABC):
    @abstractmethod
    def analyze_resume(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def generate_cover_letter(self, resume_text: str, job_text: str, tone: str = 'professional') -> str:
        pass

    @abstractmethod
    def generate_interview_questions(self, resume_text: str, job_text: str) -> list:
        pass

    @abstractmethod
    def extract_skills(self, text: str) -> list:
        pass

    @abstractmethod
    def optimize_keywords(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        pass

    @abstractmethod
    def get_ats_suggestions(self, resume_text: str, job_text: str) -> list:
        pass
