import json
import logging
from typing import Dict, Any, Optional
from django.conf import settings
from openai import OpenAI
from .base import BaseAIProvider

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseAIProvider):
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.AI_MODEL

    def _call_ai(self, system_prompt: str, user_prompt: str, response_format=None) -> str:
        kwargs = {
            'model': self.model,
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            'temperature': 0.3,
        }
        if response_format:
            kwargs['response_format'] = response_format

        try:
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f'OpenAI API error: {str(e)}')
            raise

    def analyze_resume(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        system_prompt = """You are an expert ATS (Applicant Tracking System) analyst and senior recruiter.
Analyze the resume against the job description and provide a detailed structured analysis.
Be thorough, specific, and actionable in your recommendations."""

        user_prompt = f"""Analyze this resume against the job description and return a JSON object with EXACTLY these fields:

RESUME:
{resume_text[:15000]}

JOB DESCRIPTION:
{job_text[:10000]}

Return a JSON object with this exact structure:
{{
    "ats_score": <0-100>,
    "match_percentage": <0-100>,
    "interview_readiness": <0-100>,
    "recruiter_recommendation": <"strong"|"moderate"|"weak">,
    "skills_match_score": <0-100>,
    "experience_match_score": <0-100>,
    "keyword_match_score": <0-100>,
    "education_match_score": <0-100>,
    "resume_quality_score": <0-100>,
    "matched_skills": [<skill names present in both>],
    "missing_skills": [<required skills not in resume>],
    "matched_keywords": [<keywords found in both>],
    "missing_keywords": [<keywords in job but not in resume>],
    "strengths": [<list of resume strengths for this job>],
    "weaknesses": [<list of resume weaknesses for this job>],
    "suggestions": [<actionable improvement suggestions>],
    "keyword_suggestions": [<specific keywords to add>],
    "detailed_analysis": {{
        "skills_analysis": <text>,
        "experience_analysis": <text>,
        "education_analysis": <text>,
        "overall_assessment": <text>
    }}
}}"""

        result = self._call_ai(system_prompt, user_prompt)
        return json.loads(result)

    def generate_cover_letter(self, resume_text: str, job_text: str, tone: str = 'professional') -> str:
        system_prompt = f"""You are an expert cover letter writer. Write a {tone} cover letter that:
1. Highlights relevant experience matching the job requirements
2. Shows enthusiasm for the role and company
3. Uses keywords from the job description naturally
4. Is compelling and well-structured
5. Is ready to send (no placeholders)"""

        user_prompt = f"""Write a compelling cover letter based on this resume and job description.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Write the complete cover letter (no placeholders, ready to use):"""

        return self._call_ai(system_prompt, user_prompt)

    def generate_interview_questions(self, resume_text: str, job_text: str) -> list:
        system_prompt = """You are an expert technical interviewer. Generate relevant interview questions
based on the candidate's resume and the job requirements. Include a mix of technical, behavioral,
and experience-based questions."""

        user_prompt = f"""Generate 10 interview questions for this candidate based on their resume and the job.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Return a JSON array of objects with format:
[{{"question": "...", "category": "technical|behavioral|experience|situational|general", "difficulty": "easy|medium|hard", "answer_tips": "..."}}]"""

        result = self._call_ai(system_prompt, user_prompt)
        return json.loads(result)

    def extract_skills(self, text: str) -> list:
        system_prompt = """Extract all technical skills, soft skills, tools, and technologies mentioned.
Return as a JSON array of objects with name and category."""
        user_prompt = f"Extract skills from this text:\n\n{text[:15000]}"

        result = self._call_ai(system_prompt, user_prompt)
        return json.loads(result)

    def optimize_keywords(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        system_prompt = """You are an ATS keyword optimization expert. Analyze the resume against
the job description to identify keyword gaps and optimization opportunities."""

        user_prompt = f"""Analyze keyword optimization opportunities.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Return JSON:
{{
    "missing_important_keywords": [<list>],
    "underutilized_keywords": [<in resume but could be emphasized more>],
    "keyword_density_suggestions": [<text suggestions>],
    "optimized_bullets": [<rewritten bullet points with better keywords>]
}}"""

        result = self._call_ai(system_prompt, user_prompt)
        return json.loads(result)

    def get_ats_suggestions(self, resume_text: str, job_text: str) -> list:
        system_prompt = """You are an ATS optimization expert. Provide specific actionable suggestions
to improve the resume's ATS score for this specific job."""

        user_prompt = f"""Provide 10 specific ATS optimization suggestions.

RESUME:
{resume_text[:10000]}

JOB DESCRIPTION:
{job_text[:8000]}

Return a JSON array of strings, each being a specific suggestion:"""

        result = self._call_ai(system_prompt, user_prompt)
        return json.loads(result)
