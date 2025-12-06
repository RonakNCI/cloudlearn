""" Models for StudentDiscussion, FacultyDiscussion """

from django.db import models
from main.models import Course, StudentProfile, FacultyProfile

class StudentDiscussion(models.Model):
    """ discussion model for student """
    content = models.TextField(max_length=1600)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='student_discussions')
    sent_by = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='discussions')
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta: # pylint: disable=too-few-public-methods
        """ meta """
        ordering = ['-sent_at']
    def __str__(self):
        return self.content[:30] # pylint: disable=unsubscriptable-object
    def time(self):
        """ returns time  """
        return self.sent_at.strftime("%d-%b-%y, %I:%M %p") #pylint: disable=no-member


class FacultyDiscussion(models.Model):
    """ discussion model for faculty """
    content = models.TextField(max_length=1600)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE,
        related_name='faculty_discussions')
    sent_by = models.ForeignKey(
        FacultyProfile,
        on_delete=models.CASCADE,
        related_name='discussions')
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta: # pylint: disable=too-few-public-methods
        """ meta """
        ordering = ['-sent_at']
    def __str__(self):
        return self.content[:30] # pylint: disable=unsubscriptable-object
    def time(self):
        """ returns time  """
        return self.sent_at.strftime("%d-%b-%y, %I:%M %p") #pylint: disable=no-member
