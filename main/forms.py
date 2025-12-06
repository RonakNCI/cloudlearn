""" User Authentication, Registration, and Department, Course, Feedback Forms """

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, Department, Course, CourseFeedback

# pylint: disable=too-many-ancestors
class UserSignUpForm(UserCreationForm):
    """ Register new user options for two role selection """
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices = CustomUser.USER_ROLES,
        label="Register as"
    )
    class Meta: # pylint: disable=too-few-public-methods
        """ meta  """
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2')

class LoginForm(AuthenticationForm):
    """ Login Form """
    username = forms.CharField(label="Username")
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput
    )

class DepartmentForm(forms.ModelForm):
    """ Creating and Updating Department """
    class Meta: # pylint: disable=too-few-public-methods
        """ meta  """
        model = Department
        fields = ['name', 'description']

class CourseForm(forms.ModelForm):
    """ Creating and Updating Course """
    class Meta: # pylint: disable=too-few-public-methods
        """ meta  """
        model = Course
        fields = ['name', 'department', 'faculty']

class FeedbackForm(forms.ModelForm):
    """ Submitting course """
    rating = forms.IntegerField(min_value=1, max_value=5, label="Rating (1-5)")
    class Meta: # pylint: disable=too-few-public-methods
        """ meta  """
        model = CourseFeedback
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Write your feedback here...'
                }
            ),
        }
        