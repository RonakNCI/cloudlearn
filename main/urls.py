""" URLS for all the views """

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.user_register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    path(
        'student_dashboard/departments/<int:dept_id>/',
        views.department_courses,
        name='department_courses'
    ),
    path(
        'faculty_dashboard/',
        views.faculty_dashboard,
        name='faculty_dashboard'
    ),
    path(
        'faculty_dashboard/departments/',
        views.department_list,
        name='department_list'
    ),
    path(
        'faculty_dashboard/departments/create/',
        views.department_create,
        name='department_create'
    ),
    path(
        'faculty_dashboard/departments/<int:pk>/update/',
        views.department_update,
        name='department_update'
    ),
    path(
        'faculty_dashboard/departments/<int:pk>/delete/',
        views.department_delete,
        name='department_delete'
    ),
    path(
        'faculty_dashboard/courses/',
        views.course_list,
        name='course_list'
    ),
    path(
        'faculty_dashboard/courses/create/',
        views.course_create,
        name='course_create'
    ),
    path(
        'faculty_dashboard/courses/<int:pk>/update/',
        views.course_update,
        name='course_update'
    ),
    path(
        'faculty_dashboard/courses/<int:pk>/delete/',
        views.course_delete,
        name='course_delete'
    ),
    path(
        'faculty_dashboard/courses/<int:pk>/enroll/',
        views.enroll_course,
        name='enroll_course'
    ),
    path(
        'faculty_dashboard/courses/<int:pk>/unenroll/',
        views.unenroll_course,
        name='unenroll_course'
    ),
    path(
        'student_dashboard/course/<int:pk>/feedback/submit/',
        views.submit_feedback,
        name='submit_feedback'
    ),
    path(
        'faculty_dashboard/course/<int:pk>/feedbacks/',
        views.course_feedbacks,
        name='course_feedbacks'
    ),
]
