import pytest
from apps.analysis.scoring import ATSScorer


class TestATSScorer:
    def test_calculate_score_perfect_match(self):
        data = {
            'matched_skills': ['Python', 'Django', 'React', 'PostgreSQL', 'Docker'],
            'missing_skills': [],
            'matched_keywords': ['senior', 'lead', 'architecture', 'microservices'],
            'missing_keywords': [],
            'strengths': ['Strong technical background', 'Leadership experience'],
            'weaknesses': [],
            'detailed_analysis': {
                'experience_analysis': 'strong excellent relevant good match',
                'education_analysis': 'matched meets exceeds relevant strong',
            },
        }
        result = ATSScorer.calculate_score(data)
        assert result['ats_score'] >= 80
        assert result['recruiter_recommendation'] == 'strong'
        assert result['match_percentage'] >= 80

    def test_calculate_score_no_match(self):
        data = {
            'matched_skills': [],
            'missing_skills': ['Python', 'Django', 'React', 'PostgreSQL'],
            'matched_keywords': [],
            'missing_keywords': ['senior', 'lead', 'architecture'],
            'strengths': [],
            'weaknesses': ['No relevant experience', 'Missing key skills'],
            'detailed_analysis': {
                'experience_analysis': 'limited insufficient lacking minimal',
                'education_analysis': 'missing not match below insufficient',
            },
        }
        result = ATSScorer.calculate_score(data)
        assert result['ats_score'] < 50
        assert result['recruiter_recommendation'] == 'weak'

    def test_calculate_score_partial_match(self):
        data = {
            'matched_skills': ['Python', 'Django'],
            'missing_skills': ['React', 'PostgreSQL', 'Docker'],
            'matched_keywords': ['senior'],
            'missing_keywords': ['microservices'],
            'strengths': ['Python expertise'],
            'weaknesses': ['Missing React experience'],
            'detailed_analysis': {
                'experience_analysis': 'good match relevant',
                'education_analysis': 'matched',
            },
        }
        result = ATSScorer.calculate_score(data)
        assert 40 <= result['ats_score'] <= 80
        assert result['recruiter_recommendation'] == 'moderate'

    def test_score_breakdown_weights(self):
        data = {
            'matched_skills': ['Python'], 'missing_skills': [],
            'matched_keywords': ['senior'], 'missing_keywords': [],
            'strengths': ['Strength'], 'weaknesses': [],
            'detailed_analysis': {
                'experience_analysis': 'strong excellent',
                'education_analysis': 'matched',
            },
        }
        result = ATSScorer.calculate_score(data)
        breakdown = result['score_breakdown']
        assert 'skills' in breakdown
        assert 'experience' in breakdown
        assert 'keywords' in breakdown
        assert 'education' in breakdown
        assert 'quality' in breakdown
        assert breakdown['skills']['weight'] == 0.40
        assert breakdown['experience']['weight'] == 0.25
