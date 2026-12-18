"""Defines URL patterns for flashcards."""

from django.urls import path
from . import views

app_name = 'flashcards'
urlpatterns = [
    # Home page
    path('', views.index, name="index"),
    
    # Decks page
    path('decks/', views.decks, name='decks'),
    
    # Path for a single deck (redirect, old)
    path('decks/<int:deck_id>/', views.deck, name='deck_old'),

    # Page for a single deck
    path('d/<str:link>/', views.deck_link, name='deck'),

    # Page for a single deck, with share link
    path(
        'decks/<int:deck_id>/share/<str:share_link>/', 
        views.deck, 
        name='share'
    ),  
    
    # Page to show all the cards for a deck
    path('decks/<str:link>/cards/', views.cards, name='cards'),

    # Path to start a new session
    path(
        'decks/<int:deck_id>/sessions/new/', 
        views.new_session, 
        name='new_session'
    ),
    
    # Page to study a deck
    path('study/<str:sessionId>/', views.study, name='study'),

    # Path to process the results of studying one card
    path('study/<str:sessionId>/process/', views.study_card, name='process'),
    
    # Page to download a deck as CSV
    path('decks/<str:link>/export/', views.export, name='export'),
    
    # Page to add a new deck
    path('decks/new/', views.newdeck, name='newdeck'),
    
    # Page to add new cards from a CSV file
    path('decks/<int:deck_id>/cards/import/', views.upload_csv, name='csv'),
    
    # Page to add a new card
    path('decks/<int:deck_id>/cards/new/', views.newcard, name='newcard'),
    
    # Page to rename a deck
    path('decks/<int:deck_id>/rename/', views.rename, name='rename'),
    
    # Page to edit a card'
    path(
        'decks/<int:deck_id>/cards/<int:deck_index>/edit/', 
        views.editcard, 
        name='editcard'
    ),
    
    # Page to delete a deck
    path('decks/<int:deck_id>/delete/', views.deletedeck, name='deletedeck'),
    
    # Page to delete a card
    path(
        'decks/<int:deck_id>/cards/<int:deck_index>/delete/', 
        views.deletecard, 
        name='deletecard'
    ),

    # API: Path to check if a particular card's front value is unique
    path(
        'api/decks/<int:deck_id>/checkcard', 
        views.check_card_front, 
        name='checkcard'
    ),
]
