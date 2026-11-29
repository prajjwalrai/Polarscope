"""
Media Gallery filter forms.
"""
from django import forms


class MediaFilterForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search imagery, audio, expeditions...'}))
    type = forms.ChoiceField(
        choices=[('', 'All Media Types'), ('photo', 'Photographs'), ('video', 'Video'), ('audio', 'Audio Dispatches'), ('model3d', '3D Scans')],
        required=False
    )
    category = forms.CharField(required=False)
