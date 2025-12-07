""" Main logic  """

import google.generativeai as genai
from django.shortcuts import render
from django.conf import settings
from main.models import Department, Course
from .models import ChatHistory
import os
from dotenv import load_dotenv

load_dotenv()
# Configure Gemini
genai.configure(api_key=os.getenv('api_key'))
gemini_model = genai.GenerativeModel("gemini-2.5-flash")

def build_context(user):
    """ prompt generation """
    departments = Department.objects.values_list('name', flat=True) #pylint: disable=no-member
    courses = Course.objects.values_list('name', flat=True) #pylint: disable=no-member
    last_chats = ChatHistory.objects.filter(user=user).order_by('-timestamp')[:6] #pylint: disable=no-member
    history_text = "\n".join([
        f"User: {c.message}\nAssistant: {c.response}"
        for c in reversed(last_chats)
    ])
    role = user.role if hasattr(user, "role") else "user"
    return f"""
    You are CloudLearn Assistant. You help users with departments, courses, faculty, student queries.
    User Role: {role}
    Available Departments: {', '.join(departments)}
    Available Courses: {', '.join(courses)}
    Previous conversation:
    {history_text}
    IMPORTANT:
    - Keep replies short and helpful.
    - Do not hallucinate.
    - If unsure, ask the user to clarify.
    """

def gemini_query(prompt, user):
    """ generates gemini response """
    system_context = build_context(user)
    full_prompt = f"{system_context}\n\nUser: {prompt}\nAssistant:"
    try:
        response = gemini_model.generate_content(full_prompt)
        return response.text.strip()
    except Exception as e:
        print("Gemini Error:", e)
        return "Sorry, I couldn't generate a response right now."

def chatbot_view(request):
    """ main chatbot view """
    user = request.user
    user_message = None
    bot_response = None
    chat_history = ChatHistory.objects.filter(user=user).order_by('-timestamp')[:12] #pylint: disable=no-member
    if request.method == "POST":
        user_message = request.POST.get("message")
        bot_response = gemini_query(user_message, user)
        # Save chat
        ChatHistory.objects.create( #pylint: disable=no-member
            user=user,
            message=user_message,
            response=bot_response
        )
        chat_history = ChatHistory.objects.filter(user=user).order_by('-timestamp')[:12] #pylint: disable=no-member
    dashboard_url = "student_dashboard" if user.role == "student" else "faculty_dashboard"
    return render(request, "chatbot/chatbot.html", {
        "chat_history": reversed(chat_history),
        "user_message": user_message,
        "bot_response": bot_response,
        "dashboard_url": dashboard_url,
    })
