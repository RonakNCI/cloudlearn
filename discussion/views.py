""" Main Logic for the function """

from itertools import chain
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from main.models import Course
from discussion.models import StudentDiscussion, FacultyDiscussion
from main.models import Course, FacultyProfile, StudentProfile
from discussion.forms import DiscussionForm

def get_course_discussions(course):
    """ course discussion section """
    student_dis = StudentDiscussion.objects.filter(course=course) #pylint: disable=no-member
    faculty_dis = FacultyDiscussion.objects.filter(course=course) #pylint: disable=no-member
    discussions = list(chain(student_dis, faculty_dis))
    discussions.sort(key=lambda x: x.sent_at, reverse=True)
    for dis in discussions:
        if hasattr(dis, "sent_by"):
            dis.author = dis.sent_by.user if hasattr(dis.sent_by, "user") else dis.sent_by
            # Add role to each discussion object for template
            if isinstance(dis.sent_by, FacultyProfile): #pylint: disable=no-member
                dis.author_role = "Faculty"
            else:
                dis.author_role = "Student"
    return discussions

def is_user_authorized(user, course):
    """ authorization of user """
    if user.role == "faculty":
        return course.faculty == user
    if user.role == "student" and hasattr(user, "student_profile"):
        return course in user.student_profile.course.all()
    return False

@login_required
def discussion_view(request, course_id):
    """ main discussion function """
    course = get_object_or_404(Course, id=course_id)
    if not is_user_authorized(request.user, course):
        return redirect("dashboard")
    discussions = get_course_discussions(course)
    form = DiscussionForm()
    context = {
        "course": course,
        "discussions": discussions,
        "form": form,
        "user_role": request.user.role,
    }
    return render(request, "discussion/discussion.html", context)

@login_required
def send_message(request, course_id):
    """ logic to send message """
    course = get_object_or_404(Course, id=course_id)
    if not is_user_authorized(request.user, course):
        return redirect("dashboard")
    if request.method == "POST":
        form = DiscussionForm(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"]
            if request.user.role == "faculty" and hasattr(request.user, "faculty_profile"):
                FacultyDiscussion.objects.create( #pylint: disable=no-member
                    course=course,
                    sent_by=request.user.faculty_profile,
                    content=content
                )
            elif request.user.role == "student" and hasattr(request.user, "student_profile"):
                StudentDiscussion.objects.create( #pylint: disable=no-member
                    course=course,
                    sent_by=request.user.student_profile,
                    content=content
                )
    return redirect("discussion", course_id=course.id)
