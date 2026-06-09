import pytest
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestAuthAPI:
    def setup_method(self):
        self.client = APIClient()

    def test_register(self):
        data = {
            'email': 'newuser@test.com',
            'username': 'newuser',
            'password': 'StrongPass123!',
        }
        response = self.client.post('/api/auth/register/', data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert response.data['user']['email'] == 'newuser@test.com'

    def test_login(self):
        User.objects.create_user(email='login@test.com', username='logintest', password='test1234')
        response = self.client.post('/api/auth/login/', {
            'email': 'login@test.com',
            'password': 'test1234',
        }, format='json')
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data

    def test_login_invalid(self):
        response = self.client.post('/api/auth/login/', {
            'email': 'wrong@test.com',
            'password': 'wrongpassword',
        }, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_me_authenticated(self):
        user = User.objects.create_user(email='me@test.com', username='metest', password='pass1234')
        self.client.force_authenticate(user=user)
        response = self.client.get('/api/auth/me/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == 'me@test.com'

    def test_me_unauthenticated(self):
        response = self.client.get('/api/auth/me/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
