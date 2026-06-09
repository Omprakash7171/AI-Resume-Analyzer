import pytest
from django.contrib.auth import get_user_model
from apps.accounts.models import Profile, Skill, AuditLog

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            email='test@example.com',
            username='testuser',
            password='testpass123',
        )
        assert user.email == 'test@example.com'
        assert user.username == 'testuser'
        assert user.check_password('testpass123')
        assert user.is_active
        assert not user.is_staff
        assert not user.is_superuser

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            email='admin@example.com',
            username='admin',
            password='admin123',
        )
        assert admin.is_staff
        assert admin.is_superuser

    def test_email_unique(self):
        User.objects.create_user(email='same@example.com', username='user1', password='pass1')
        with pytest.raises(Exception):
            User.objects.create_user(email='same@example.com', username='user2', password='pass2')

    def test_user_str(self):
        user = User.objects.create_user(email='str@test.com', username='strtest', password='pass')
        assert str(user) == 'str@test.com'

    def test_increment_analysis_count(self):
        user = User.objects.create_user(email='count@test.com', username='count', password='pass')
        assert user.analysis_count == 0
        user.increment_analysis_count()
        user.refresh_from_db()
        assert user.analysis_count == 1


@pytest.mark.django_db
class TestProfileModel:
    def test_profile_created_with_user(self):
        user = User.objects.create_user(email='prof@test.com', username='prof', password='pass')
        profile = Profile.objects.create(user=user)
        assert profile.user == user
        assert not profile.is_actively_looking

    def test_profile_str(self):
        user = User.objects.create_user(email='prof2@test.com', username='prof2', password='pass')
        profile = Profile.objects.create(user=user, headline='Software Engineer')
        assert profile.headline == 'Software Engineer'


@pytest.mark.django_db
class TestSkillModel:
    def test_create_skill(self):
        skill = Skill.objects.create(name='Python', category='technical')
        assert skill.name == 'Python'
        assert skill.category == 'technical'
        assert str(skill) == 'Python'

    def test_skill_unique(self):
        Skill.objects.create(name='Unique Skill', category='technical')
        with pytest.raises(Exception):
            Skill.objects.create(name='Unique Skill', category='soft')


@pytest.mark.django_db
class TestAuditLogModel:
    def test_create_audit_log(self):
        user = User.objects.create_user(email='audit@test.com', username='audit', password='pass')
        log = AuditLog.objects.create(
            user=user, action='login', entity_type='user',
            description='User logged in',
        )
        assert log.action == 'login'
        assert log.entity_type == 'user'
