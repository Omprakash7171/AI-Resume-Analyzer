import json
import logging
from typing import Dict, Any
from django.conf import settings
import google.generativeai as genai
from .base import BaseAIProvider

logger = logging.getLogger(__name__)


class GeminiProvider(BaseAIProvider):
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')

    def _call_ai(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f'Gemini API error: {str(e)}')
            raise

    def analyze_resume(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        prompt = f"""You are an expert ATS analyst. Analyze this resume against the job description.
Return ONLY a valid JSON object without any markdown formatting.

RESUME:
{resume_text[:15000]}

JOB DESCRIPTION:
{job_text[:10000]}

Return this exact JSON structure:
{{
    "ats_score": <0-100>,
    "match_percentage": <0-100>,
    "interview_readiness": <0-100>,
    "recruiter_recommendation": "strong" or "moderate" or "weak",
    "skills_match_score": <0-100>,
    "experience_match_score": <0-100>,
    "keyword_match_score": <0-100>,
    "education_match_score": <0-100>,
    "resume_quality_score": <0-100>,
    "matched_skills": [],
    "missing_skills": [],
    "matched_keywords": [],
    "missing_keywords": [],
    "strengths": [],
    "weaknesses": [],
    "suggestions": [],
    "keyword_suggestions": [],
    "detailed_analysis": {{
        "skills_analysis": "",
        "experience_analysis": "",
        "education_analysis": "",
        "overall_assessment": ""
    }}
}}"""

        result = self._call_ai(prompt)
        result = result.strip()
        if result.startswith('```json'):
            result = result[7:]
        if result.endswith('```'):
            result = result[:-3]
        return json.loads(result.strip())

    def generate_cover_letter(self, resume_text: str, job_text: str, tone: str = 'professional') -> str:
        prompt = f"""Write a {tone} cover letter based on this resume and job description.
Make it compelling, specific, and ready to use.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Write the complete cover letter:"""
        return self._call_ai(prompt)

    def generate_interview_questions(self, resume_text: str, job_text: str) -> list:
        prompt = f"""Generate 10 interview questions as a JSON array.
Each question object: {{"question": "", "category": "technical|behavioral|experience|situational|general", "difficulty": "easy|medium|hard", "answer_tips": ""}}

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Return ONLY the JSON array:"""
        result = self._call_ai(prompt)
        return json.loads(result)

    def extract_skills(self, text: str) -> list:
        prompt = f"""Extract all skills from this text. Return as JSON array of {{"name": "", "category": "technical|soft|domain|tool|other"}}

TEXT:
{text[:15000]}

Return ONLY the JSON array:"""
        result = self._call_ai(prompt)
        return json.loads(result)

    def optimize_keywords(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        prompt = f"""Analyze keyword optimization opportunities.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Return ONLY JSON:
{{"missing_important_keywords": [], "underutilized_keywords": [], "keyword_density_suggestions": [], "optimized_bullets": []}}"""
        result = self._call_ai(prompt)
        return json.loads(result)

    def get_ats_suggestions(self, resume_text: str, job_text: str) -> list:
        prompt = f"""Provide 10 ATS optimization suggestions as a JSON array of strings.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Return ONLY the JSON array:"""
        result = self._call_ai(prompt)
        return json.loads(result)
