from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import *

class UserSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices = CustomUser.USER_ROLES, label="Register as")
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2')

class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Username")
    password = forms.CharField(label="Password", widget=forms.PasswordInput)
    
class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']
        
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'department', 'faculty']
        
class FeedbackForm(forms.ModelForm):
    rating = forms.IntegerField(min_value=1, max_value=5, label="Rating (1-5)")

    class Meta:
        model = CourseFeedback
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write your feedback here...'}),
        }