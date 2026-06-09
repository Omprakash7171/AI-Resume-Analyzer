# ResumeIQ AI

> AI-Powered Resume Optimization Platform — Land more interviews with data-driven resume analysis.

[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://python.org)
[![Django](https://img.shields.io/badge/Django-5.1-green)](https://djangoproject.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)](https://postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-7-red)](https://redis.io)
[![Docker](https://img.shields.io/badge/Docker-ready-brightgreen)](https://docker.com)

## Overview

ResumeIQ AI is a production-grade SaaS application that helps job seekers optimize their resumes for specific job descriptions using AI-powered analysis and ATS (Applicant Tracking System) evaluation. Built with enterprise architecture patterns, it features a modular monolith design with async task processing, RESTful APIs, and a modern responsive UI.

### Key Features

- **AI Resume Analysis** — GPT-4/Gemini-powered resume-job comparison
- **ATS Scoring** — Multi-factor scoring (Skills 40%, Experience 25%, Keywords 15%, Education 10%, Quality 10%)
- **Skill Matching** — Automated identification of matched/missing skills with market demand scores
- **Keyword Optimization** — ATS keyword gap analysis with actionable suggestions
- **PDF Reports** — Professional downloadable reports with full score breakdowns
- **Cover Letter Generator** — AI-generated tailored cover letters
- **Interview Question Generator** — Role-specific practice questions with answer tips
- **Resume Version Comparison** — Track score improvements across versions
- **Dark Mode** — Full theme support
- **RESTful API** — Comprehensive API with Swagger/Redoc documentation

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, Django 5.1, Django REST Framework |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| AI | OpenAI GPT-4 / Google Gemini Pro |
| Task Queue | Celery + Redis Broker |
| Frontend | Bootstrap 5, Chart.js, Inter Font |
| PDF | WeasyPrint |
| Container | Docker, Docker Compose |
| Web Server | Nginx + Gunicorn |

## Architecture

```
resumeiq_ai/
├── config/                 # Django configuration
│   ├── settings/
│   │   ├── base.py        # Base settings
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py            # Root URL configuration
│   └── wsgi.py            # WSGI entrypoint
├── apps/
│   ├── accounts/          # User auth, profiles, skills
│   ├── resumes/           # Resume upload, parsing, versions
│   ├── jobs/              # Job descriptions, keywords
│   ├── analysis/          # AI engine, scoring, reports
│   │   └── ai_engine/     # OpenAI/Gemini providers
│   ├── dashboard/         # Dashboard stats, activities
│   ├── notifications/     # User notifications
│   ├── cover_letter/      # Cover letter generation
│   └── interview/         # Interview question generation
├── templates/             # Jinja2 templates
│   ├── pages/            # Landing, 404, 500
│   ├── accounts/         # Login, register, profile
│   ├── dashboard/        # Dashboard home
│   ├── resumes/          # Upload, list, detail
│   ├── jobs/             # Create, list, detail
│   ├── analysis/         # New, detail, report, compare
│   ├── notifications/    # Notification list
│   ├── cover_letter/     # Cover letter views
│   ├── interview/        # Interview question views
│   └── partials/         # Navbar, footer
├── static/               # CSS, JS
├── tasks/                # Celery async tasks
├── media/                # User uploads
├── docker/               # Docker configs
│   └── nginx/            # Nginx configuration
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL 16+
- Redis 7+
- OpenAI or Gemini API key

### Local Development

```bash
# 1. Clone and enter directory
git clone <repo-url>
cd resumeiq-ai

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment
cp .env.example .env
# Edit .env with your database credentials and API keys

# 5. Create database
createdb resumeiq

# 6. Run migrations
python manage.py migrate

# 7. Create superuser
python manage.py createsuperuser

# 8. Start Redis (required for Celery)
redis-server

# 9. Start Celery worker (new terminal)
celery -A tasks.celery_app worker --loglevel=info

# 10. Run development server
python manage.py runserver
```

### Docker Deployment

```bash
# Build and start all services
docker-compose up -d --build

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput

# Access at http://localhost
```

## Database Design

### Entity-Relationship Summary

```
User (1) ---- (N) Resume
User (1) ---- (1) Profile
User (1) ---- (N) JobDescription
User (1) ---- (N) Analysis
User (1) ---- (N) Notification
User (1) ---- (N) CoverLetter
User (1) ---- (N) InterviewQuestion

Resume (1) ---- (N) Analysis
Resume (1) ---- (N) ResumeVersion
Resume (1) ---- (N) ResumeSkill
Resume (1) ---- (N) ResumeEducation
Resume (1) ---- (N) ResumeExperience

JobDescription (1) ---- (N) Analysis
JobDescription (1) ---- (N) JobRequirement
JobDescription (1) ---- (N) JobKeyword

Analysis (1) ---- (1) AnalysisReport
Analysis (1) ---- (N) ScoreBreakdown
Analysis (1) ---- (N) SkillAnalysis
```

### Indexing Strategy

- All foreign keys indexed for JOIN performance
- Composite indexes on `(user, -created_at)` for timeline queries
- Index on `status` for analysis filtering
- Index on `file_hash` for duplicate detection
- Index on `share_token` for shared report access
- Index on `skill_name` for skill lookups

## API Documentation

Interactive API documentation is available at:

- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`
- **OpenAPI Schema**: `http://localhost:8000/api/schema/`

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | User registration |
| POST | `/api/auth/login/` | JWT login |
| GET | `/api/auth/me/` | Current user profile |
| POST | `/api/resumes/upload/` | Upload resume |
| GET | `/api/resumes/` | List resumes |
| POST | `/api/jobs/create/` | Create job description |
| POST | `/api/analysis/create/` | Start analysis |
| GET | `/api/analysis/` | List analyses |
| GET | `/api/analysis/{id}/` | Analysis details |
| GET | `/api/analysis/{id}/report/` | Full report |
| GET | `/api/dashboard/stats/` | Dashboard statistics |
| GET | `/api/notifications/` | User notifications |
| POST | `/api/cover-letter/generate/{id}/` | Generate cover letter |

### Authentication

All API endpoints (except register/login) require JWT authentication:

```
Authorization: Bearer <access_token>
```

## AI Analysis Engine

### Scoring Logic

```
ATS Score = (
    Skills Match × 0.40 +
    Experience Match × 0.25 +
    Keyword Match × 0.15 +
    Education Match × 0.10 +
    Resume Quality × 0.10
)
```

### Analysis Flow

1. Resume text extraction (PDF/DOCX parsing)
2. Job description parsing and keyword extraction
3. AI-powered comparison (OpenAI GPT-4 or Gemini Pro)
4. Custom scoring algorithm computation
5. Report generation and notification

### Provider Support

- **OpenAI**: GPT-4 with structured JSON output
- **Google Gemini**: Gemini Pro with text generation
- **Extensible**: Add custom providers via `BaseAIProvider`

## Security

- **Authentication**: JWT (access + refresh tokens), session fallback
- **CSRF**: Enabled with cookie-based tokens
- **XSS**: Content-Type nosniff, XSS filter headers
- **SQL Injection**: Django ORM parameterized queries
- **File Uploads**: Extension validation, size limits, hash verification
- **Rate Limiting**: Middleware-based per-user rate limiting
- **Environment**: All secrets via environment variables
- **Headers**: HSTS, X-Frame-Options, Referrer-Policy

## Testing

```bash
# Run all tests
pytest

# With coverage report
pytest --cov=apps --cov-report=html

# Run specific app tests
pytest apps/accounts/tests/
pytest apps/analysis/tests/
```

## Performance Optimizations

- **Database**: Connection pooling, query optimization, strategic indexes
- **Caching**: Redis for session storage, API response caching
- **Async Processing**: Celery for long-running AI analysis tasks
- **Static Files**: Gzip compression, cache headers, CDN-ready
- **Frontend**: Lazy loaded charts, optimized asset delivery

## Deployment

### Production Checklist

- [ ] Set `DJANGO_ENV=production`
- [ ] Generate strong `DJANGO_SECRET_KEY`
- [ ] Configure PostgreSQL with proper credentials
- [ ] Set up Redis with authentication
- [ ] Configure email provider (SMTP)
- [ ] Set up SSL certificate (Let's Encrypt)
- [ ] Configure logging to external service
- [ ] Set up monitoring (Sentry, Grafana)
- [ ] Configure database backups
- [ ] Enable CDN for static/media files
- [ ] Set up CI/CD pipeline

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Django secret key | (required) |
| `DJANGO_DEBUG` | Debug mode | `True` |
| `DB_NAME` | Database name | `resumeiq` |
| `DB_USER` | Database user | `resumeiq` |
| `DB_PASSWORD` | Database password | `resumeiq` |
| `DB_HOST` | Database host | `localhost` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `OPENAI_API_KEY` | OpenAI API key | (optional) |
| `GEMINI_API_KEY` | Google Gemini API key | (optional) |
| `AI_PROVIDER` | AI provider (`openai`/`gemini`) | `openai` |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Run tests (`pytest`)
4. Commit changes (`git commit -m 'Add amazing feature'`)
5. Push to branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request

## License

MIT License — see `LICENSE` for details.

---

Built with ❤️ for job seekers everywhere.
