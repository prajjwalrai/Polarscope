"""
Dashboard content management forms.
"""
from django import forms


class ResourceAdminForm(forms.Form):
    title = forms.CharField(max_length=255, widget=forms.TextInput(attrs={'class': 'input-field'}))
    abstract = forms.CharField(widget=forms.Textarea(attrs={'class': 'input-field', 'rows': 4}))
    type = forms.ChoiceField(choices=[('dataset', 'Dataset'), ('publication', 'Publication'), ('report', 'Technical Report'), ('protocol', 'Field Protocol')])
    category_id = forms.CharField(required=False)
    status = forms.ChoiceField(choices=[('draft', 'Draft'), ('review', 'In Review'), ('published', 'Published')])
