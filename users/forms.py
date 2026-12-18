from django import forms
from .models import CustomUser
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

class UsernameForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username']
        labels = {'username': 'New username'}

class NewUserForm(UserCreationForm):
    email = forms.EmailField(required=False, help_text='Optional. Add a valid email address')
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2']
    def clean_email(self):
        email = self.cleaned_data['email']
        if email == '': email = None
        elif CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Email already exists")
        return email
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
