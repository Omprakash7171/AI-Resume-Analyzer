import logging
import re
from typing import Dict, Any, Optional, List
from .base import BaseAIProvider

logger = logging.getLogger(__name__)

STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of',
    'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
    'may', 'might', 'shall', 'can', 'need', 'dare', 'ought', 'used', 'this', 'that',
    'these', 'those', 'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves',
    'you', 'your', 'yours', 'yourself', 'he', 'him', 'his', 'himself', 'she',
    'her', 'hers', 'herself', 'it', 'its', 'itself', 'they', 'them', 'their',
    'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 'these',
    'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has',
    'had', 'having', 'do', 'does', 'did', 'doing', 'would', 'could', 'should',
    'might', 'must', 'shall', 'can', 'will', 'just', 'don', 'doesn', 'didn', 'won',
    'wouldn', 'couldn', 'shouldn', 'mightn', 'mustn', 'shan', 'needn', 'daren',
    'about', 'above', 'after', 'again', 'all', 'also', 'any', 'because', 'before',
    'between', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
    'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just',
    'over', 'under', 'up', 'down', 'out', 'off', 'into', 'through', 'during',
    'before', 'after', 'above', 'below', 'between', 'under', 'again', 'further',
    'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'each',
    'every', 'both', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
    'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
    '&', '-', '–', '•',
}


def _tokenize(text: str) -> List[str]:
    text = text.lower()
    tokens = re.findall(r'[a-z]+', text)
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 2]


def _extract_skill_phrases(text: str) -> List[str]:
    known_skills = [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'php',
        'swift', 'kotlin', 'go', 'rust', 'scala', 'perl', 'r', 'matlab', 'sql',
        'django', 'flask', 'fastapi', 'spring', 'rails', 'laravel', 'react', 'angular',
        'vue', 'svelte', 'node', 'express', 'nextjs', 'nuxt', 'gatsby',
        'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'terraform', 'ansible',
        'jenkins', 'gitlab', 'github', 'git', 'ci/cd', 'devops',
        'postgresql', 'mysql', 'mongodb', 'redis', 'elasticsearch', 'cassandra',
        'kafka', 'rabbitmq', 'graphql', 'rest', 'grpc',
        'html', 'css', 'sass', 'less', 'bootstrap', 'tailwind',
        'machine learning', 'deep learning', 'ai', 'nlp', 'computer vision',
        'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
        'agile', 'scrum', 'jira', 'confluence', 'slack',
        'photoshop', 'illustrator', 'figma', 'sketch', 'adobe xd',
        'excel', 'word', 'powerpoint', 'outlook', 'sharepoint',
        'communication', 'leadership', 'teamwork', 'problem solving',
        'haircut', 'barber', 'styling', 'hair', 'grooming', 'fade', 'beard',
        'trim', 'shave', 'scissors', 'clippers', 'straight razor',
        'customer service', 'scheduling', 'appointment', 'inventory',
        'licensed', 'certification', 'cosmetology', 'barbering',
        'home care', 'caregiver', 'elderly', 'patient', 'medication',
        'bathing', 'grooming', 'companionship', 'meal prep', 'housekeeping',
        'transportation', 'mobility', 'hygiene', 'dementia', 'alzheimer',
        'vitals', 'hha', 'cna', 'personal care', 'assisted living',
        'nursing', 'healthcare', 'medical', 'hospital', 'clinic',
        'teaching', 'education', 'curriculum', 'classroom', 'student',
        'retail', 'sales', 'cashier', 'merchandise', 'customer',
        'restaurant', 'server', 'chef', 'cook', 'kitchen', 'hospitality',
        'administrative', 'office', 'receptionist', 'clerical', 'data entry',
        'accounting', 'bookkeeping', 'quickbooks', 'payroll', 'invoicing',
        'project management', 'pmp', 'pmi', 'budget', 'timeline',
        'safety', 'compliance', 'osha', 'regulations', 'training',
        'bilingual', 'spanish', 'french', 'mandarin', 'english',
    ]
    text_lower = text.lower()
    found = []
    for skill in known_skills:
        if skill in text_lower:
            found.append(skill.title())
    return found


def _compute_overlap(resume_tokens: List[str], job_tokens: List[str]) -> float:
    if not job_tokens:
        return 0.5
    resume_set = set(resume_tokens)
    job_set = set(job_tokens)
    if not job_set:
        return 0.5
    overlap = resume_set & job_set
    ratio = len(overlap) / len(job_set)
    return min(ratio, 1.0)


class MockAIProvider(BaseAIProvider):
    def __init__(self):
        self.model = 'mock'

    def analyze_resume(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        resume_tokens = _tokenize(resume_text)
        job_tokens = _tokenize(job_text)
        overlap = _compute_overlap(resume_tokens, job_tokens)

        resume_skills = _extract_skill_phrases(resume_text)
        job_skills = _extract_skill_phrases(job_text)
        matched_skills = [s for s in resume_skills if s.lower() in (js.lower() for js in job_skills)]
        missing_skills = [s for s in job_skills if s.lower() not in (rs.lower() for rs in resume_skills)]

        if matched_skills or missing_skills:
            skills_ratio = len(matched_skills) / (len(matched_skills) + len(missing_skills)) if (matched_skills or missing_skills) else 0
        else:
            skills_ratio = overlap

        all_tokens = set(resume_tokens) | set(job_tokens)
        matched_keywords = list(set(resume_tokens) & set(job_tokens))[:8]
        missing_keywords = list(set(job_tokens) - set(resume_tokens))[:8]

        ats_score = min(100, max(5, round(skills_ratio * 65 + overlap * 35)))
        match_pct = min(100, max(5, round(skills_ratio * 100)))

        if ats_score >= 75:
            recommendation = 'strong'
        elif ats_score >= 45:
            recommendation = 'moderate'
        else:
            recommendation = 'weak'

        strengths = self._generate_strengths(matched_skills, resume_skills, skills_ratio)
        weaknesses = self._generate_weaknesses(missing_skills, skills_ratio)
        suggestions = self._generate_suggestions(missing_skills, missing_keywords, ats_score)
        keyword_suggestions = self._generate_keyword_suggestions(missing_skills, missing_keywords)

        return {
            'ats_score': ats_score,
            'match_percentage': match_pct,
            'interview_readiness': min(100, max(0, round(ats_score * 0.6 + skills_ratio * 80 * 0.4))),
            'recruiter_recommendation': recommendation,
            'skills_match_score': min(100, round(skills_ratio * 100)),
            'experience_match_score': min(100, round(overlap * 100)),
            'keyword_match_score': min(100, round(overlap * 100)),
            'education_match_score': min(100, max(30, round(overlap * 70 + 30))),
            'resume_quality_score': min(100, max(40, 70 - round((1 - skills_ratio) * 30))),
            'matched_skills': matched_skills[:8] or (['Communication'] if overlap > 0.1 else []),
            'missing_skills': missing_skills[:8] or (['Industry-specific experience'] if skills_ratio < 0.5 else []),
            'matched_keywords': matched_keywords[:8],
            'missing_keywords': missing_keywords[:8],
            'strengths': strengths[:4],
            'weaknesses': weaknesses[:3],
            'suggestions': suggestions[:4],
            'keyword_suggestions': keyword_suggestions[:4],
            'detailed_analysis': {
                'skills_analysis': self._skills_analysis(matched_skills, missing_skills, skills_ratio),
                'experience_analysis': self._exp_analysis(overlap, ats_score),
                'education_analysis': self._edu_analysis(ats_score),
                'overall_assessment': self._overall(ats_score, recommendation, len(matched_skills), len(missing_skills)),
            },
        }

    def _generate_strengths(self, matched, resume_skills, ratio) -> list:
        if not matched:
            return ['Good communication skills', 'Professional work ethic', 'Reliable and dependable']
        s = [f'Strong {s} experience relevant to this role' for s in matched[:2]]
        if resume_skills:
            s.append(f'Background includes {", ".join(resume_skills[:2])}')
        if ratio > 0.5:
            s.append('Skills are well-aligned with job requirements')
        return s or ['Good communication skills']

    def _generate_weaknesses(self, missing, ratio) -> list:
        if not missing:
            return ['Could strengthen niche industry experience']
        w = [f'Missing {m}' for m in missing[:2]]
        if ratio < 0.3:
            w.append('Significant skill gaps for this position')
        return w or ['Limited directly relevant experience']

    def _generate_suggestions(self, missing, missing_kw, score) -> list:
        s = []
        for m in missing[:3]:
            s.append(f'Add "{m}" experience to your resume')
        for kw in missing_kw[:2]:
            s.append(f'Incorporate keywords related to "{kw}"')
        if score < 50:
            s.append('Consider gaining relevant certifications or experience')
        return s + ['Tailor your resume summary to highlight transferable skills']

    def _generate_keyword_suggestions(self, missing, missing_kw) -> list:
        s = [f'Include "{m}" in your skills section' for m in missing[:2]]
        s += [f'Add keywords like "{kw}"' for kw in missing_kw[:2]]
        return s

    def _skills_analysis(self, matched, missing, ratio) -> str:
        if ratio > 0.7:
            return 'The candidate has strong skill alignment with the job requirements.'
        elif ratio > 0.4:
            return f'The candidate has moderate skill alignment. {len(matched)} skills match but {len(missing)} important skills are missing.'
        return f'The candidate lacks most required skills. Only {len(matched)} of {len(matched) + len(missing)} required skills are present. Significant upskilling is needed.'

    def _exp_analysis(self, overlap, score) -> str:
        if overlap > 0.3:
            return 'The candidate has some overlapping experience with the job requirements. More targeted experience would strengthen the application.'
        return 'The candidate\'s experience does not closely align with this role. Transferable skills may apply but direct experience is limited.'

    def _edu_analysis(self, score) -> str:
        return 'The candidate meets basic education requirements. Additional certifications in the relevant field would be beneficial.'

    def _overall(self, score, rec, matched_count, missing_count) -> str:
        if score >= 75:
            return 'The candidate is a strong match for this position. Skills and experience align well with job requirements.'
        elif score >= 45:
            return f'The candidate is a moderate match. {matched_count} skills match, but {missing_count} key requirements need attention.'
        return f'The candidate is a weak match for this position. Significant gaps exist with {missing_count} missing required skills. Consider whether transferable experience is sufficient.'

    def generate_cover_letter(self, resume_text: str, job_text: str, tone: str = 'professional') -> str:
        resume_skills = _extract_skill_phrases(resume_text)
        job_skills = _extract_skill_phrases(job_text)
        matched = [s for s in resume_skills if s.lower() in (js.lower() for js in job_skills)]
        skills_line = f"My background in {', '.join(resume_skills[:3])}" if resume_skills else "My professional background and experience"
        match_line = f"My {', '.join(matched[:2])} skills directly align with your requirements." if matched else "I am eager to bring my skills and experience to this role."
        return (
            f"Dear Hiring Manager,\n\n"
            f"I am writing to express my strong interest in the position. "
            f"{skills_line} makes me a strong candidate for this opportunity. "
            f"{match_line}\n\n"
            f"Throughout my career, I have developed expertise that would allow me to contribute effectively "
            f"to your team. I am confident in my ability to deliver results and grow within your organization.\n\n"
            f"Thank you for considering my application. I look forward to discussing how my skills and "
            f"experience can contribute to your success.\n\n"
            f"Sincerely,\n[Your Name]"
        )

    def generate_interview_questions(self, resume_text: str, job_text: str) -> list:
        resume_skills = _extract_skill_phrases(resume_text)
        job_skills = _extract_skill_phrases(job_text)
        skill_focus = job_skills[:3] if job_skills else resume_skills[:3]
        return [
            {"question": f"Describe your experience with {', '.join(skill_focus[:2])}.", "category": "technical", "difficulty": "medium", "answer_tips": "Provide specific examples with measurable outcomes"},
            {"question": "How do you handle challenging situations in the workplace?", "category": "behavioral", "difficulty": "medium", "answer_tips": "Use the STAR method"},
            {"question": "Tell us about a time you worked effectively in a team.", "category": "behavioral", "difficulty": "medium", "answer_tips": "Highlight your role and contribution"},
            {"question": "What motivated you to apply for this position?", "category": "general", "difficulty": "easy", "answer_tips": "Connect your skills to the role requirements"},
            {"question": "How do you stay updated with industry trends?", "category": "behavioral", "difficulty": "easy", "answer_tips": "Discuss professional development activities"},
            {"question": "Describe a difficult problem you solved.", "category": "problem_solving", "difficulty": "hard", "answer_tips": "Walk through your problem-solving process"},
            {"question": "Where do you see your career in the next 3-5 years?", "category": "general", "difficulty": "easy", "answer_tips": "Align your goals with the company direction"},
            {"question": "How do you prioritize tasks under pressure?", "category": "situational", "difficulty": "medium", "answer_tips": "Discuss time management techniques"},
            {"question": "What would you do if you disagreed with a supervisor's approach?", "category": "situational", "difficulty": "medium", "answer_tips": "Emphasize respectful communication"},
            {"question": "Tell us about a time you went above and beyond.", "category": "behavioral", "difficulty": "medium", "answer_tips": "Show initiative and dedication"},
        ]

    def extract_skills(self, text: str) -> list:
        return [{"name": s, "category": "skill"} for s in _extract_skill_phrases(text)[:10]]

    def optimize_keywords(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        job_tokens = _tokenize(job_text)
        resume_tokens = _tokenize(resume_text)
        missing = list(set(job_tokens) - set(resume_tokens))
        return {
            'missing_important_keywords': missing[:5],
            'underutilized_keywords': list(set(resume_tokens) & set(job_tokens))[:3],
            'keyword_density_suggestions': [f'Increase mentions of important terms from the job description such as "{kw}"' for kw in missing[:2]] if missing else ['Your resume contains relevant keywords'],
            'optimized_bullets': ['Review job description and rephrase bullet points to match required qualifications and terminology'],
        }

    def get_ats_suggestions(self, resume_text: str, job_text: str) -> list:
        job_tokens = _tokenize(job_text)
        resume_tokens = _tokenize(resume_text)
        missing = list(set(job_tokens) - set(resume_tokens))
        suggestions = []
        if missing:
            suggestions.append(f'Add keywords like "{missing[0]}" to your resume')
            suggestions.append(f'Incorporate more terminology from the job description')
        suggestions += [
            'Include specific metrics and achievements in your bullet points',
            'Ensure your resume format is ATS-friendly (avoid tables and graphics)',
            'Use action verbs at the start of bullet points',
            'Quantify your achievements with numbers where possible',
            'Tailor your professional summary to match the job description',
            'Include relevant certifications and continuing education',
            'Highlight transferable skills if direct experience is limited',
        ]
        return suggestions[:10]
