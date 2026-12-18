from django.contrib import admin
from django.contrib.auth.models import User
from .models import Deck, Card, Session

# Register your models here.

admin.site.register(Deck)
admin.site.register(Card)
admin.site.register(Session)
