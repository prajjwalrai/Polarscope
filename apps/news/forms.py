"""
News filter forms.
"""
from django import forms


class NewsFilterForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search field dispatches & bulletins...'}))
    category = forms.CharField(required=False)
