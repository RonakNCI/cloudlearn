""" Main Logic for the function """
from django.views.decorators.http import require_http_methods
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Avg, Count
from .forms import (
    UserSignUpForm,
    LoginForm,
    DepartmentForm,
    CourseForm,
    FeedbackForm
)
from .models import (
    CustomUser,
    StudentProfile,
    FacultyProfile,
    Department,
    Course,
    CourseFeedback
)

#Create your views here
def is_faculty(user):
    """ Checks for user """
    return user.is_authenticated and user.role == 'faculty'

# Logins
@require_http_methods(["GET", "POST"])
def user_register(request):
    """ user registration """
    if request.method == 'POST':
        form = UserSignUpForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data['role']
            user.save()
            if user.role == 'student':
                StudentProfile.objects.create(user=user) #pylint: disable=no-member
            else:
                FacultyProfile.objects.create(user=user) #pylint: disable=no-member
            login(request, user)
            return redirect('home')
    else:
        form = UserSignUpForm()
    return render(request, 'main/register.html', {'form': form})

def user_login(request):
    """ user logins """
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = LoginForm()
    return render(request, 'main/login.html', {'form': form})

def user_logout(request):
    """ user logouts """
    logout(request)
    return redirect('login')
    
@require_http_methods(["GET"])
def home(request):
    """ first page to see """
    if request.user.is_authenticated:
        if request.user.role == 'student':
            return redirect('student_dashboard')
        if request.user.role == 'faculty':
            return redirect('faculty_dashboard')
    return redirect('login')

# Dashboards
@require_http_methods(["GET"])
@login_required
def student_dashboard(request):
    """ visible to students """
    departments = Department.objects.all() #pylint: disable=no-member
    student_profile = StudentProfile.objects.get(user=request.user) #pylint: disable=no-member
    enrolled_courses = student_profile.course.all()
    for course in enrolled_courses:
        course.avg_rating = CourseFeedback.objects.filter( #pylint: disable=no-member
            course=course
            ).aggregate(
                Avg('rating')
                )['rating__avg']
    return render(
        request,
        'main/student_dashboard.html',
        {'departments': departments, 'enrolled_courses': enrolled_courses})

@login_required
def department_courses(request, dept_id):
    """ department level courses """
    department = get_object_or_404(Department, pk=dept_id)
    courses = department.courses.all()
    return render(
        request,
        'main/department_courses.html',
        {'department': department, 'courses': courses})

@require_http_methods(["POST", "GET"])
@login_required
def faculty_dashboard(request):
    """ visible to faculty  """
    courses = Course.objects.filter(faculty=request.user).annotate( #pylint: disable=no-member
        avg_rating=Avg('feedbacks__rating'),
        feedback_count=Count('feedbacks')
    )
    return render(request, 'main/faculty_dashboard.html')

# Department Section
@require_http_methods(["GET"])
@login_required
@user_passes_test(is_faculty)
def department_list(request):
    """ lists of department """
    departments = Department.objects.all() #pylint: disable=no-member
    return render(
        request,
        'main/department_list.html',
        {'departments': departments})

@login_required
@user_passes_test(is_faculty)
def department_create(request):
    """ creating department """
    if request.method == "POST":
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            owned = request.session.get("my_departments", [])
            owned.append(dept.id)
            request.session["my_departments"] = owned
            return redirect('department_list')
    else:
        form = DepartmentForm()
    return render(
        request,
        'main/department_create.html',
        {'form': form, 'title': 'Add Department'})

@login_required
@user_passes_test(is_faculty)
def department_update(request, pk):
    """ updates department """
    if pk not in request.session.get("my_departments", []):
        return redirect('department_list')
    department = Department.objects.get(pk=pk) #pylint: disable=no-member
    form = DepartmentForm(request.POST or None, instance = department)
    if form.is_valid():
        form.save()
        return redirect('department_list')
    return render(
        request,
        'main/department_create.html',
        {'form': form, 'title': 'Update Department'})

@login_required
@user_passes_test(is_faculty)
def department_delete(request,pk):
    """ delete department """
    if pk not in request.session.get("my_departments", []):
        return redirect('department_list')
    department = Department.objects.get(pk=pk) #pylint: disable=no-member
    if request.method == "POST":
        department.delete()
        return redirect('department_list')
    return render(
        request,
        'main/department_delete.html',
        {'department': department})

@require_http_methods(["GET"])
@login_required
@user_passes_test(is_faculty)
def course_list(request):
    """ lists course """
    courses = Course.objects.all() #pylint: disable=no-member
    return render(
        request,
        'main/course_list.html',
        {'courses': courses})

@login_required
@user_passes_test(is_faculty)
def course_create(request):
    """ creating course """
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.faculty = request.user
            form.save()
            return redirect('course_list')
    else:
        form = CourseForm()
    return render(
        request,
        'main/course_create.html',
        {'form': form, 'title': 'Add Course'})

@login_required
@user_passes_test(is_faculty)
def course_update(request, pk):
    """ updates the course """
    course = get_object_or_404(Course, pk=pk)
    if course.faculty != request.user:
        return redirect('course_list')  # faculty cannot edit others' courses
    form = CourseForm(request.POST or None, instance=course)
    if form.is_valid():
        form.save()
        return redirect('course_list')
    return render(
        request,
        'main/course_create.html',
        {'form': form, 'title': 'Edit Course'})

@login_required
@user_passes_test(is_faculty)
def course_delete(request, pk):
    """ deletes the course """
    course = get_object_or_404(Course, pk=pk)
    if course.faculty != request.user:
        return redirect('course_list')
    if request.method == "POST":
        course.delete()
        return redirect('course_list')
    return render(
        request,
        'main/course_delete.html',
        {'course': course})

@login_required
def enroll_course(request, pk):
    """ can enroll into the course """
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    course = get_object_or_404(Course, pk=pk)
    student_profile.course.add(course)
    return redirect('student_dashboard')

@login_required
def unenroll_course(request, pk):
    """ getting out of the course """
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    course = get_object_or_404(Course, pk=pk)
    student_profile.course.remove(course)
    return redirect('student_dashboard')

#Feebacks n Ratings section
@login_required
def submit_feedback(request, pk):
    """ reviews given to course """
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    course = get_object_or_404(Course, pk=pk)
    # Ensure student is enrolled
    if course not in student_profile.course.all():
        return redirect('student_dashboard')
    try:
        feedback = CourseFeedback.objects.get(student=student_profile, course=course) #pylint: disable=no-member
    except CourseFeedback.DoesNotExist: #pylint: disable=no-member
        feedback = None
    if request.method == "POST":
        form = FeedbackForm(request.POST, instance=feedback)
        if form.is_valid():
            new_feedback = form.save(commit=False)
            new_feedback.student = student_profile
            new_feedback.course = course
            new_feedback.save()
            return redirect('student_dashboard')
    else:
        form = FeedbackForm(instance=feedback)
    return render(
        request,
        'main/submit_feedback.html',
        {'form': form, 'course': course})

@login_required
@user_passes_test(is_faculty)
def course_feedbacks(request, pk):
    """ reviews to course """
    course = get_object_or_404(Course, pk=pk)
    if course.faculty != request.user:
        return redirect('course_list')
    feedbacks = course.feedbacks.all()
    average = CourseFeedback.average_rating(course) #pylint: disable=no-member
    return render(
        request,
        'main/course_feedbacks.html',
        {'course': course,
        'feedbacks': feedbacks,
        'average': average})
