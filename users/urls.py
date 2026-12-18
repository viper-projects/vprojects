"""Defines URL pattersns for the users app."""

from django.urls import path, include
from django.contrib.auth import views as auth_views
from django_ratelimit.decorators import ratelimit
from . import views

app_name = 'users'
urlpatterns = [
    # Specific login URL (to apply rate limit).
    path(
        'login/',
        ratelimit(key='ip', rate='15/m', block=True)(auth_views.LoginView.as_view()),
        name='login'
    ),
    # Specific password change URL
    path(
        'pwdchange',
        ratelimit(key='ip', rate='15/m', block=True)(auth_views.PasswordChangeView.as_view()),
        name='password_change'
    ),
    # Include default auth URLs.
    path('', include('django.contrib.auth.urls')),
    # Page for a new user to sign up.
    path('signup/', views.signup, name='signup'),
    # Page to delete a user's account.
    path('deleteuser/', views.deleteuser, name='deleteuser'),
]
