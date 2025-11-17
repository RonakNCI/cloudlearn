from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from main.models import Course
from discussion.models import StudentDiscussion, FacultyDiscussion
from discussion.forms import DiscussionForm
from itertools import chain


# -----------------------------
# Helper: Get all discussions for a course
# -----------------------------
def get_course_discussions(course):
    student_dis = StudentDiscussion.objects.filter(course=course)
    faculty_dis = FacultyDiscussion.objects.filter(course=course)
    discussions = list(chain(student_dis, faculty_dis))
    discussions.sort(key=lambda x: x.sent_at, reverse=True)

    for dis in discussions:
        if hasattr(dis, "sent_by"):
            dis.author = dis.sent_by.user if hasattr(dis.sent_by, "user") else dis.sent_by
            # Add role to each discussion object for template
            dis.author_role = "Faculty" if dis.sent_by.__class__.__name__ == "FacultyProfile" else "Student"

    return discussions


# -----------------------------
# Check if user can access course
# -----------------------------
def is_user_authorized(user, course):
    if user.role == "faculty":
        return course.faculty == user
    elif user.role == "student" and hasattr(user, "student_profile"):
        return course in user.student_profile.course.all()
    return False


# -----------------------------
# Discussion Page
# -----------------------------
@login_required
def discussion_view(request, course_id):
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


# -----------------------------
# Send Message
# -----------------------------
@login_required
def send_message(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if not is_user_authorized(request.user, course):
        return redirect("dashboard")

    if request.method == "POST":
        form = DiscussionForm(request.POST)
        if form.is_valid():
            content = form.cleaned_data["content"]
            if request.user.role == "faculty" and hasattr(request.user, "faculty_profile"):
                FacultyDiscussion.objects.create(
                    course=course,
                    sent_by=request.user.faculty_profile,
                    content=content
                )
            elif request.user.role == "student" and hasattr(request.user, "student_profile"):
                StudentDiscussion.objects.create(
                    course=course,
                    sent_by=request.user.student_profile,
                    content=content
                )
    return redirect("discussion", course_id=course.id)
