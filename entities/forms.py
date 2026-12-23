from django import forms

from .models import Entity


class EntityForm(forms.ModelForm):
    class Meta:
        model = Entity
        fields = ['EntityName', 'Comments']

    def clean_EntityName(self):
        return self.cleaned_data['EntityName'].strip()
