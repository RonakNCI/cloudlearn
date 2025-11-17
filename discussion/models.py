from django.db import models
from main.models import Course, StudentProfile, FacultyProfile


class StudentDiscussion(models.Model):
    content = models.TextField(max_length=1600)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='student_discussions')
    sent_by = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='discussions')
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return self.content[:30]

    def time(self):
        return self.sent_at.strftime("%d-%b-%y, %I:%M %p")


class FacultyDiscussion(models.Model):
    content = models.TextField(max_length=1600)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='faculty_discussions')
    sent_by = models.ForeignKey(FacultyProfile, on_delete=models.CASCADE, related_name='discussions')
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return self.content[:30]

    def time(self):
        return self.sent_at.strftime("%d-%b-%y, %I:%M %p")

