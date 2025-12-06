""" URLS for all the views """

from django.urls import path
from . import views

urlpatterns = [
    path(
        'student_dashboard/chatbot/',
        views.chatbot_view,
        name='chatbot_student'),
    # path('faculty_dashboard/chatbot/', views.chatbot_view, name='chatbot_faculty'),
]
