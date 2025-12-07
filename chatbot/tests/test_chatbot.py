import pytest
import os
from dotenv import load_dotenv
from django.urls import reverse
from django.contrib.auth import get_user_model
from chatbot.views import build_context, gemini_query
from unittest.mock import patch, MagicMock
from main.models import Department, Course
from chatbot.models import ChatHistory

load_dotenv()
User = get_user_model()

@pytest.mark.django_db
def test_build_context_basic():
    user = User.objects.create_user(username=os.getenv(username), password=os.getenv(password), role="student")
    Department.objects.create(name="Science")
    Course.objects.create(name="Math")

    ctx = build_context(user)

    assert "Science" in ctx
    assert "Math" in ctx
    assert "User Role: student" in ctx


@pytest.mark.django_db
@patch("chatbot.views.gemini_model")
def test_gemini_query(mock_gemini_model):
    user = User.objects.create_user(username="test", password="1234", role="student")

    # mock response
    mock_response = MagicMock()
    mock_response.text = "Mock reply"
    mock_gemini_model.generate_content.return_value = mock_response

    output = gemini_query("Hello", user)

    assert output == "Mock reply"
    mock_gemini_model.generate_content.assert_called()


@pytest.mark.django_db
@patch("chatbot.views.gemini_query", return_value="Hello student!")
def test_chatbot_view_post(mock_query, client):
    user = User.objects.create_user(username="test", password="1234", role="student")
    client.login(username="test", password="1234")

    response = client.post(reverse("chatbot_view"), {"message": "Hi"})

    assert response.status_code == 200
    assert ChatHistory.objects.count() == 1
    assert "Hello student!" in response.content.decode()
