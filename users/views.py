from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.models import User
from django_ratelimit.decorators import ratelimit
from .forms import UsernameForm, NewUserForm
from django.core.exceptions import PermissionDenied
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required

# Create your views here.

@ratelimit(key='ip', rate='15/m', block=True)
def signup(request):
    if request.method != 'POST':
        form = NewUserForm()
    else:
        form = NewUserForm(data=request.POST)
        if form.is_valid():
            new_user = form.save()
            login(request, new_user)
            if request.GET.get('from', None) == 'fc':
                return redirect('flashcards:index')
            return redirect('main:index')
    context = {'form': form, 'title': 'Sign up', 'submit_text': 'Sign up', 'focus': 'id_username'}
    return render(request, 'registration/signup.html', context)

def settings(request):
    return render(request, 'registration/settings.html')

@login_required
def deleteuser(request):
    if request.method == 'POST':
        user = request.user
        user.delete()
        return redirect('flashcards:index')
    return render(request, 'registration/deleteuser.html')
