"""
Outreach and feedback forms.
"""
from django import forms


class FeedbackForm(forms.Form):
    name = forms.CharField(max_length=120, widget=forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Your Name'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'input-field', 'placeholder': 'your.email@example.org'}))
    message = forms.CharField(widget=forms.Textarea(attrs={'class': 'input-field', 'rows': 4, 'placeholder': 'Share your feedback, inquiry, or question...'}))
