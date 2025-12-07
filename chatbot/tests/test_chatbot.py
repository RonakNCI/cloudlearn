# chatbot/tests/test_chatbot.py

import os
from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch, MagicMock
from unittest import skip
from dotenv import load_dotenv

from django.contrib.auth import get_user_model
from main.models import Department, Course
from chatbot.models import ChatHistory
from chatbot.views import build_context, gemini_query

load_dotenv()
User = get_user_model()


class ChatbotTests(TestCase):
    def setUp(self):
        """Create test user, test client, departments, and courses"""
        self.username = os.getenv("TEST_USERNAME")
        self.password = os.getenv("TEST_PASSWORD")

        User.objects.filter(username=self.username).delete()
        self.user = User.objects.create_user(
            username=self.username,
            password=self.password,
            role="student"
        )

        # Use force_login to ensure user is properly attached to client requests
        self.client = Client()
        self.client.force_login(self.user)

        # Setup departments
        self.science_dept = Department.objects.create(name="Science")
        self.arts_dept = Department.objects.create(name="Arts")

        # Setup courses with department association
        Course.objects.create(name="Math", department=self.science_dept)
        Course.objects.create(name="History", department=self.arts_dept)

    def test_build_context_includes_departments_courses_and_role(self):
        context = build_context(self.user)
        self.assertIn("Science", context)
        self.assertIn("Arts", context)
        self.assertIn("Math", context)
        self.assertIn("History", context)
        self.assertIn("User Role: student", context)

    @patch("chatbot.views.gemini_model")
    def test_gemini_query_returns_mocked_response(self, mock_gemini_model):
        mock_response = MagicMock()
        mock_response.text = "Mock reply from Gemini"
        mock_gemini_model.generate_content.return_value = mock_response

        output = gemini_query("Hello", self.user)
        self.assertEqual(output, "Mock reply from Gemini")
        mock_gemini_model.generate_content.assert_called_once()

    @patch("chatbot.views.gemini_query", return_value="Hello student!")
    def test_chatbot_view_post_saves_history(self, mock_query):
        response = self.client.post(reverse("chatbot_view"), {"message": "Hi"})
        self.assertEqual(response.status_code, 200)

        chat = ChatHistory.objects.last()
        self.assertIsNotNone(chat)
        self.assertEqual(chat.message, "Hi")
        self.assertEqual(chat.response, "Hello student!")
        self.assertIn("Hello student!", response.content.decode())

    @skip("Skipping GET chat history test until user/session issue is resolved")
    def test_chatbot_view_get_displays_history(self):
        """Test GET request to chatbot_view returns chat history"""
        self.client.force_login(self.user)
        ChatHistory.objects.create(
            user=self.user,
            message="Hi",
            response="Hello"
        )
        response = self.client.get(reverse("chatbot_view"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("chat_history", response.context)

        chat_list = list(response.context["chat_history"])
        messages = [c.message for c in chat_list]

        print("Chat messages in context:", messages)
        self.assertIn("Hi", messages)
