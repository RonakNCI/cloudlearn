import pytest
import os
from dotenv import load_dotenv
from django.urls import reverse
from django.contrib.auth import get_user_model
from chatbot.views import build_context, gemini_query
from unittest.mock import patch, MagicMock
from main.models import Department, Course
from chatbot.models import ChatHistory

# Load environment variables
load_dotenv()
User = get_user_model()

def get_test_user():
    """Helper to create a user from env vars"""
    username = os.getenv("TEST_USERNAME")
    password = os.getenv("TEST_PASSWORD")
    user = User.objects.create_user(username=username, password=password, role="student")
    return user, username, password


@pytest.mark.django_db
def test_build_context_basic():
    user, _, _ = get_test_user()
    Department.objects.create(name="Science")
    Course.objects.create(name="Math")

    ctx = build_context(user)

    assert "Science" in ctx
    assert "Math" in ctx
    assert "User Role: student" in ctx


@pytest.mark.django_db
@patch("chatbot.views.gemini_model")
def test_gemini_query(mock_gemini_model):
    user, _, _ = get_test_user()

    mock_response = MagicMock()
    mock_response.text = "Mock reply"
    mock_gemini_model.generate_content.return_value = mock_response

    output = gemini_query("Hello", user)

    assert output == "Mock reply"
    mock_gemini_model.generate_content.assert_called()


@pytest.mark.django_db
@patch("chatbot.views.gemini_query", return_value="Hello student!")
def test_chatbot_view_post(mock_query, client):
    user, username, password = get_test_user()
    client.login(username=username, password=password)

    response = client.post(reverse("chatbot_view"), {"message": "Hi"})

    assert response.status_code == 200
    assert ChatHistory.objects.count() == 1
    assert "Hello student!" in response.content.decode()


@pytest.mark.django_db
def test_chatbot_view_get(client):
    user, username, password = get_test_user()
    client.login(username=username, password=password)

    response = client.get(reverse("chatbot_view"))

    assert response.status_code == 200
    assert "chat_history" in response.context
