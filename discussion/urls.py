""" URLS for all discussion views """
from django.urls import path
from . import views

urlpatterns = [
    path(
        'student_dashboard/course/<int:course_id>/discussion/',
        views.discussion_view,
        name='discussion'),
    path(
        'student_dashboard/course/<int:course_id>/discussion/send/',
        views.send_message,
        name='send_message'),
    path(
        'faculty_dashboard/course/<int:course_id>/discussion/',
        views.discussion_view,
        name='discussion_faculty'),
    path(
        'faculty_dashboard/course/<int:course_id>/discussion/send/',
        views.send_message,
        name='send_message_faculty'),
]
