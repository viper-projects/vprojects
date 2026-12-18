from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Session, Deck, Card
from django.contrib.auth.models import User

class DeckForm(forms.ModelForm):
    class Meta:
        model = Deck
        fields = ['name', 'public']
        labels = {'public': 'Make public'}

class CardForm(forms.ModelForm):
    class Meta:
        model = Card
        fields = ['front', 'back']

class CSVForm(forms.Form):
    file = forms.FileField()
