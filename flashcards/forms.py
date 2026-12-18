from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Session, Deck, Card
from django.contrib.auth.models import User

class DeckForm(forms.ModelForm):
    class Meta:
        model = Deck
        fields = ['name', 'status']
        labels = {'status': 'Share status'}

class CardForm(forms.ModelForm):
    class Meta:
        model = Card
        fields = ['front', 'back']

class CSVForm(forms.Form):
    file = forms.FileField()

class SessionForm(forms.Form):
    reverse = forms.CharField(max_length=5)

class StudyForm(forms.Form):
    good = forms.CharField(max_length=5)
    card = forms.CharField()
