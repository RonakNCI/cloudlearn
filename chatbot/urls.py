""" URLS for all the views """

from django.urls import path
from .views import chatbot_view
from . import views

urlpatterns = [
    path("chat/", chatbot_view, name="chatbot_view"),
    path(
        'student_dashboard/chatbot/',
        views.chatbot_view,
        name='chatbot_student'),
    # path('faculty_dashboard/chatbot/', views.chatbot_view, name='chatbot_faculty'),
]
