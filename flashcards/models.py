from django.db import models
from users.models import CustomUser

class Deck(models.Model):
    name = models.CharField(max_length=200)
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    public = models.BooleanField()
    share_link = models.CharField(max_length=16, blank=True, null=True)
    has_session = models.BooleanField()

    def __str__(self):
        if len(self.name) <= 50:
            return self.name
        else:
            return f"{self.name[:25]}..."

class Card(models.Model):
    front = models.CharField(max_length=200)
    back = models.CharField(max_length=200)
    deck = models.ForeignKey(Deck, on_delete=models.CASCADE)
    deck_index = models.IntegerField()

    def __str__(self):
        return f"{self.id}"

class Session(models.Model):
    owner = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True)
    date_started = models.DateTimeField(auto_now_add=True)
    name = models.CharField(max_length=200, blank=True)
    session_deck = models.ForeignKey(Deck, on_delete=models.CASCADE)
    reverse = models.BooleanField()
    cards = models.JSONField(blank=True)
    completed = models.JSONField(blank=True)
    deck_length = models.IntegerField()
    last_index = models.IntegerField(null=True, blank=True)
    last_card = models.JSONField(null=True, blank=True)
    last_good = models.BooleanField(null=True, blank=True)

    def __str__(self):
        return self.name

