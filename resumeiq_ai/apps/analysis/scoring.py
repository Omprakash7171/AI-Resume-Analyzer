from typing import Dict, Any, List


class ATSScorer:
    WEIGHTS = {
        'skills': 0.40,
        'experience': 0.25,
        'keywords': 0.15,
        'education': 0.10,
        'quality': 0.10,
    }

    @classmethod
    def calculate_score(cls, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        skills_score = cls._calculate_skills_score(
            analysis_data.get('matched_skills', []),
            analysis_data.get('missing_skills', []),
        )
        experience_score = cls._calculate_experience_score(
            analysis_data.get('detailed_analysis', {}).get('experience_analysis', ''),
        )
        keyword_score = cls._calculate_keyword_score(
            analysis_data.get('matched_keywords', []),
            analysis_data.get('missing_keywords', []),
        )
        education_score = cls._calculate_education_score(
            analysis_data.get('detailed_analysis', {}).get('education_analysis', ''),
        )
        quality_score = cls._calculate_quality_score(
            analysis_data.get('strengths', []),
            analysis_data.get('weaknesses', []),
        )

        ats_score = round(
            skills_score * cls.WEIGHTS['skills'] +
            experience_score * cls.WEIGHTS['experience'] +
            keyword_score * cls.WEIGHTS['keywords'] +
            education_score * cls.WEIGHTS['education'] +
            quality_score * cls.WEIGHTS['quality']
        )

        ats_score = min(100, max(0, ats_score))

        match_percentage = round(
            skills_score * 0.35 + experience_score * 0.25 +
            keyword_score * 0.15 + education_score * 0.15 +
            quality_score * 0.10
        )
        match_percentage = min(100, max(0, match_percentage))

        interview_readiness = round(
            ats_score * 0.6 + skills_score * 0.4
        )
        interview_readiness = min(100, max(0, interview_readiness))

        if ats_score >= 75:
            recommendation = 'strong'
        elif ats_score >= 50:
            recommendation = 'moderate'
        else:
            recommendation = 'weak'

        return {
            'ats_score': ats_score,
            'match_percentage': match_percentage,
            'interview_readiness': interview_readiness,
            'recruiter_recommendation': recommendation,
            'skills_match_score': round(skills_score),
            'experience_match_score': round(experience_score),
            'keyword_match_score': round(keyword_score),
            'education_match_score': round(education_score),
            'resume_quality_score': round(quality_score),
            'score_breakdown': {
                'skills': {'score': round(skills_score), 'weight': cls.WEIGHTS['skills'], 'weighted': round(skills_score * cls.WEIGHTS['skills'])},
                'experience': {'score': round(experience_score), 'weight': cls.WEIGHTS['experience'], 'weighted': round(experience_score * cls.WEIGHTS['experience'])},
                'keywords': {'score': round(keyword_score), 'weight': cls.WEIGHTS['keywords'], 'weighted': round(keyword_score * cls.WEIGHTS['keywords'])},
                'education': {'score': round(education_score), 'weight': cls.WEIGHTS['education'], 'weighted': round(education_score * cls.WEIGHTS['education'])},
                'quality': {'score': round(quality_score), 'weight': cls.WEIGHTS['quality'], 'weighted': round(quality_score * cls.WEIGHTS['quality'])},
            },
        }

    @staticmethod
    def _calculate_skills_score(matched: List[str], missing: List[str]) -> float:
        total = len(matched) + len(missing)
        if total == 0:
            return 50.0
        ratio = len(matched) / total
        score = ratio * 100
        return score

    @staticmethod
    def _calculate_experience_score(experience_analysis: str) -> float:
        positive_indicators = ['strong', 'excellent', 'relevant', 'good match', 'well-aligned', 'comprehensive']
        negative_indicators = ['limited', 'insufficient', 'lacking', 'minimal', 'not relevant', 'gap']

        analysis_lower = experience_analysis.lower()
        positive_count = sum(1 for ind in positive_indicators if ind in analysis_lower)
        negative_count = sum(1 for ind in negative_indicators if ind in analysis_lower)

        if positive_count == 0 and negative_count == 0:
            return 50.0

        total = positive_count + negative_count
        if total == 0:
            return 50.0
        score = (positive_count / total) * 100
        return score

    @staticmethod
    def _calculate_keyword_score(matched: List[str], missing: List[str]) -> float:
        total = len(matched) + len(missing)
        if total == 0:
            return 50.0
        ratio = len(matched) / total
        score = ratio * 100
        return score

    @staticmethod
    def _calculate_education_score(education_analysis: str) -> float:
        positive = ['matched', 'meets', 'exceeds', 'relevant', 'strong', 'good']
        negative = ['missing', 'not match', 'below', 'insufficient', 'lacking']

        analysis_lower = education_analysis.lower()
        pos_count = sum(1 for p in positive if p in analysis_lower)
        neg_count = sum(1 for n in negative if n in analysis_lower)

        if pos_count == 0 and neg_count == 0:
            return 50.0
        total = pos_count + neg_count
        if total == 0:
            return 50.0
        score = (pos_count / total) * 100
        return score

    @staticmethod
    def _calculate_quality_score(strengths: List[str], weaknesses: List[str]) -> float:
        total = len(strengths) + len(weaknesses)
        if total == 0:
            return 50.0
        ratio = len(strengths) / total
        score = ratio * 100
        return score
