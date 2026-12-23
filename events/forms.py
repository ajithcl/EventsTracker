import datetime

from django import forms

from .models import Event


class EventForm(forms.ModelForm):
    EventDate = forms.DateField(required=False)

    class Meta:
        model = Event
        fields = ['EventDate', 'EventName', 'Comments']

    def clean_EventDate(self):
        return self.cleaned_data.get('EventDate') or datetime.date.today()
