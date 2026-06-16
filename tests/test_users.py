import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from users.models import CustomUser


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_user_registration_success(api_client):
    """ტესტი: წარმატებული რეგისტრაცია და ვალიდაცია"""
    url = reverse('auth_register')
    data = {
        "username": "giorgi",
        "email": "giorgi@example.com",
        "phone_number": "+995599112233",
        "password": "SecurePassword123",
        "recovery_question": "pet",
        "recovery_answer": "Doggy"
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == 201
    assert "access" in response.data
    assert response.data["user"]["is_email_verified"] is True


@pytest.mark.django_db
def test_user_registration_invalid_password(api_client):
    """ტესტი: პაროლის ვალიდაციის ჩავარდნა (არ აქვს დიდი ასო)"""
    url = reverse('auth_register')
    data = {
        "username": "giorgi2",
        "email": "giorgi2@example.com",
        "password": "lowercase123",  # არასწორია
        "recovery_question": "pet",
        "recovery_answer": "Doggy"
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == 400
    assert "password" in response.data


@pytest.mark.django_db
def test_password_recovery(api_client):
    """ტესტი: პაროლის აღდგენა საიდუმლო კითხვით"""
    # ჯერ ვქმნით იუზერს
    user = CustomUser.objects.create_user(username="testuser", email="test@test.com", password="OldPassword1")
    user.set_recovery_answer("Tbilisi")
    user.save()

    url = reverse('password_recovery')
    data = {
        "email": "test@test.com",
        "recovery_answer": "Tbilisi",
        "new_password": "NewSecretPassword1"
    }
    response = api_client.post(url, data, format='json')
    assert response.status_code == 200

    # ვამოწმებთ, მუშაობს თუ არა ახალი პაროლი
    user.refresh_from_db()
    assert user.check_password("NewSecretPassword1") is True