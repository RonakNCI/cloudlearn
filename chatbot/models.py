""" Models for ChatHistory """

from django.db import models
from django.conf import settings

class ChatHistory(models.Model):
    """ to store chathistory """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE)
    message = models.TextField()
    response = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.message[:50]}" #pylint: disable=no-member,unsubscriptable-object
