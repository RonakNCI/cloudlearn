from django import forms

class DiscussionForm(forms.Form):
    content = forms.CharField(
        max_length=1600,
        required=True,
        label='',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Write a message...',
                'type': 'text',
            }
        )
    )
