"""
Authentication and user profile forms.
"""
from django import forms


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'input-field', 'placeholder': 'name@institution.org'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'input-field', 'placeholder': '••••••••'}))


class RegisterForm(forms.Form):
    full_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Dr. Jane Polar'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'input-field', 'placeholder': 'jane@institution.org'}))
    institution = forms.CharField(max_length=200, required=False, widget=forms.TextInput(attrs={'class': 'input-field', 'placeholder': 'Polar Research Institute'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'input-field', 'placeholder': '••••••••'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'input-field', 'placeholder': '••••••••'}))
