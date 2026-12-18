"""Defines URL patterns for flashcards."""

from django.urls import path
from . import views

app_name = 'flashcards'
urlpatterns = [
    # Home page
    path('', views.index, name="index"),
    
    # Decks page
    path('decks/', views.decks, name='decks'),
    
    # Page for a single deck
    path('decks/<int:deck_id>/', views.deck, name='deck'),

    # Page for a single deck, with share link
    path(
        'decks/<int:deck_id>/share/<str:share_link>/', 
        views.deck, 
        name='share'
    ),

    # Page for a shared deck
    path('decks/shared/<str:link>/', views.shared_deck, name='shared'),
    
    # Page to show all the cards for a deck
    path('decks/<int:deck_id>/cards/', views.cards, name='cards'),

    # Path to start a new session
    path(
        'decks/<int:deck_id>/sessions/new/', 
        views.new_session, 
        name='new_session'
    ),
    
    # Page to study a deck
    path('study/<str:sessionId>/', views.study, name='study'),

    # Path to process the results pf studying one card
    path('study/<str:sessionId>/process/', views.study_card, name='process'),
    
    # Page to download a deck as CSV
    path('decks/<int:deck_id>/export/', views.export, name='export'),
    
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

    # API: Get a random string to share a deck
    path('api/share/<int:deck_id>/', views.get_share_link, name='sharelink'),
]
