""" Models for Users, departments, profiles, courses and  feedbacks"""

from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    """ User model with role selection """
    USER_ROLES = (
        ('student', 'Student'),
        ('faculty', 'Faculty'),
    )
    role = models.CharField(max_length=10, choices=USER_ROLES)
    def __str__(self):
        return f"{self.username} ({self.role})"

class StudentProfile(models.Model):
    """ Student profile contains courses and departments """
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )
    course = models.ManyToManyField(
        'Course',
        related_name='students',
        blank=True
    )
    department = models.ForeignKey(
        'Department',
        on_delete = models.CASCADE,
        null=True,
        related_name='students'
    )
    def __str__(self):
        return self.user.username #pylint: disable=no-member

class FacultyProfile(models.Model):
    """ Faculty model for faculty members """
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='faculty_profile'
    )
    department = models.ForeignKey(
        'Department',
        on_delete = models.CASCADE,
        null=True,
        related_name='faculties'
    )
    def __str__(self):
        return self.user.username # pylint: disable=E1101

class Department(models.Model):
    """ Department model """
    name = models.CharField(max_length=100, null=False)
    description = models.TextField(null=True, blank=True)
    def __str__(self):
        return str(self.name)

class Course(models.Model):
    """ Course model belongs to department and assigned a faculty """
    name = models.CharField(max_length=100, null=False)
    department = models.ForeignKey(
        Department,
        on_delete = models.CASCADE,
        null=False,
        related_name='courses'
    )
    faculty = models.ForeignKey(
        CustomUser,
        limit_choices_to={'role': 'faculty'},
        on_delete = models.SET_NULL,
        null=True,
        blank=True
    )
    def __str__(self):
        return str(self.name)

class CourseFeedback(models.Model):  # pylint: disable=R0903
    """ Feedback model storing course reviews """
    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    rating = models.IntegerField(default = 1)
    comment = models.TextField(null=True, blank=True)
    # name = models.CharField(max_length=10, default=None)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: # pylint: disable=too-few-public-methods
        """ Options for feedback model """
        unique_together = ('student', 'course')
        verbose_name = "Course Feedback"
    def __str__(self):
        return f"{self.student.user.username} - {self.course.name} ({self.rating})" #pylint: disable=no-member
    # def average_rating(course):
    #     """ returns avg rating for a course """
    #     feedbacks = course.feedbacks.all()
    #     if feedbacks.exists():
    #         return sum(f.rating for f in feedbacks) / feedbacks.count()
    #     return 0
