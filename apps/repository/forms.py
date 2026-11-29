"""
Repository filter and submission forms.
"""
from django import forms


class ResourceFilterForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search papers, data, reports...'}))
    category = forms.CharField(required=False)
    type = forms.ChoiceField(
        choices=[('', 'All Types'), ('dataset', 'Dataset'), ('publication', 'Publication'), ('report', 'Technical Report'), ('protocol', 'Field Protocol')],
        required=False
    )
