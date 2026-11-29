"""
Core application forms.
"""
from django import forms


class SearchForm(forms.Form):
    q = forms.CharField(max_length=200, required=False, widget=forms.TextInput(attrs={
        'placeholder': 'Search polar science resources, news, expeditions...',
        'class': 'w-full px-4 py-2 rounded-lg bg-surface-800 border border-surface-700 text-slate-100 placeholder-slate-400 focus:outline-none focus:border-cyan-500'
    }))
