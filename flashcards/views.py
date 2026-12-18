from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import Deck, Card, Session
from users.models import CustomUser
from secrets import choice
from .forms import DeckForm, CardForm, CSVForm, SessionForm, StudyForm
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from io import StringIO
import base64, csv

# Create your views here.

def random_seq_(length=16):
    chars = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
    random_seq = []
    for i in range(length):
        random_seq.append(choice(chars))
    return ''.join(random_seq)

def start_session_(deck_id, request, user=None, reverse=False):
    cards = []
    session_id = random_seq_()
    deck = get_object_or_404(Deck, id=deck_id)
    for card in Card.objects.filter(deck=deck):
        if card.deck == deck:
            cards.append([card.front, card.back])
    new_session = Session(
        owner=user,
        name=session_id,
        session_deck=deck,
        cards=cards,
        deck_length=len(cards),
        completed=[],
        reverse=reverse
    )
    if user:
        for session in Session.objects.filter(owner_id=user.id):
            session.delete()
    else:
        name = request.COOKIES.get(f'session_{deck_id}', None)
        if name: Session.objects.get(name=name).delete()
    new_session.save()
    return new_session.name

def check_obj_owner_(request, obj):
    if request.user != obj.owner:
        raise PermissionDenied

def get_permissions_(request, deck):
    if request.user == deck.owner:
        return True

def study_control_repeat_(session):
    used_card = session.last_card
    good = session.last_good
    if not session.deck_length: session.deck_length = len(session.cards)
    if good == True and used_card in session.cards:
        session.cards.remove(used_card)
        session.completed.append(used_card)
    elif good == False:
        for i in range(0, 3):
            session.cards.append(used_card)
        session.deck_length += 3
    session.save()

def study_control_finish_(request, session):
    if len(session.cards) == 0:
        session.delete()
        response = render(request, 'flashcards/completed.html')
        response.delete_cookie(f'session_{session.session_deck_id}')
        return response

def study_choose_card_(session):
    used_card = session.last_card
    if not all(c == session.cards[0] for c in session.cards):
        available = [c for c in session.cards if c != used_card]
    else: available = session.cards
    card = choice(available)
    card_number = session.cards.index(card)
    return card, card_number

def study_get_percent_(session):
    completed_len = len(session.completed)
    percent = round((completed_len / session.deck_length) * 100, 1)
    return int(percent) if percent == int(percent) else percent

def sanitize_(value):
    if not value: return ''
    DANGEROUS  = ('=', '+', '-', '@', '\t', '\r')
    if str(value).startswith(DANGEROUS):
        return f"'{value}"
    return value

def create_csv_(deck, header=False):
    cards = Card.objects.filter(deck=deck)
    fake_file = StringIO()
    csv_data = [[sanitize_(card.front), sanitize_(card.back)] for card in cards]
    csv.writer(fake_file).writerows(csv_data)
    return f'#separator:Comma\n{fake_file.getvalue()}' if header else fake_file.getvalue()

def get_data_url_(text):
    code = base64.b64encode(text.encode('utf-8')).decode('utf-8')
    data_url = f'data:text/csv;base64,{code}'
    return data_url

def create_card_(**info):
    deck = info['deck']
    for card in deck.card_set.all():
        if card.front == info['front']:
            return None
    return Card(**info)

def index(request):
    return render(request, 'flashcards/index.html')

def decks(request):
    all_decks = Deck.objects.order_by('-id')
    my_decks = []
    public_decks = []
    my_public_decks = False
    for deck in all_decks:
        if request.user == deck.owner:
            my_decks.append(deck)
        if deck.public:
            if request.user == deck.owner: my_public_decks = True
            else: public_decks.append(deck)
    context = {
        'my_decks': my_decks, 
        'public_decks': public_decks, 
        'my_public_decks': my_public_decks,
    }
    return render(request, 'flashcards/decks.html', context)

def deck(request, deck_id, share_link=None):
    deck = get_object_or_404(Deck, id=deck_id)
    user = request.user
    if not deck.public and not get_permissions_(request, deck):
        raise PermissionDenied
    context = {'deck': deck}
    if not Card.objects.filter(deck_id=deck_id):
        context['empty'] = True
    if isinstance(user, CustomUser):
        try:
            session = Session.objects.get(
                session_deck_id=deck_id, 
                owner_id=user.id
            )
        except Session.DoesNotExist: pass
        else:
            context['resume'] = session.name
    else:
        if session_id := request.COOKIES.get(f'session_{deck_id}', None):
            if Session.objects.filter(name=session_id).exists():
                context['resume'] = session_id
    if share_link: context['share_link'] = share_link
    context['authenticated'] = get_permissions_(request, deck)
    return render(request, 'flashcards/deck.html', context)

def shared_deck(request, link):
    deck = get_object_or_404(Deck, share_link=link);
    context = {'deck': deck}
    if not Card.objects.filter(deck_id=deck.id):
        context['empty'] = True
    context['authenticated'] = get_permissions_(request, deck)
    return render(request, 'flashcards/deck.html', context)

def cards(request, deck_id):
    cards = Card.objects.filter(deck_id=deck_id)
    number = len(cards)
    if number == 0:
        return redirect('flashcards:deck', deck_id=deck_id)
    deck = get_object_or_404(Deck, id=deck_id)
    context = {
        'deck': deck,
        'cards': cards,
        'number': number
    }
    context['authenticated'] = get_permissions_(request, deck)
    return render(request, 'flashcards/cards.html', context)

def export(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    if not deck.public: check_obj_owner_(request, deck)
    filename = '_'.join(deck.name.lower().split())
    context = {'deck': deck, 'filename': filename, 'checked': ''}
    if request.GET.get('anki'):
        context['checked'] = 'checked'
        csv_data = create_csv_(deck, header=True)
    else:
        csv_data = create_csv_(deck)
    data_url = get_data_url_(csv_data)
    context['data_url'] = data_url
    return render(request, 'flashcards/download.html', context)

def study(request, sessionId):
    session = get_object_or_404(Session, name=sessionId)
    if session.owner is not None:
        check_obj_owner_(request, session)
    else:
        if not request.COOKIES.get(f'session_{session.session_deck_id}', None):
            raise PermissionDenied
    study_control_repeat_(session)
    finish = study_control_finish_(request, session)
    if finish: return finish
    card, card_number = study_choose_card_(session)
    percent = study_get_percent_(session)
    percent_text = percent if percent >= 0 else "Less than 0"
    context = {
        'study': True,
        'card_front': card[0],
        'card_back': card[1],
        'session': session,
        'card_number': card_number,
        'deck': session.session_deck,
        'percent': percent,
        'percent_text': percent_text,
        'reverse': session.reverse,
    }
    if session.reverse:
        context['card_front'] = card[1]
        context['card_back'] = card[0]
    return render(request, 'flashcards/study.html', context)

def new_session(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    if request.method == 'POST':
        form = SessionForm(data=request.POST)
        if form.is_valid():
            reverse = form.cleaned_data['reverse']
            if isinstance(request.user, CustomUser):
                if reverse == 'true':
                    session = start_session_(deck_id, request, request.user, True)
                else:
                    session = start_session_(deck_id, request, request.user)
                response = redirect('flashcards:study', sessionId=session)
            else:
                if reverse == 'true':
                    session = start_session_(deck_id, request, reverse=True)
                else:
                    session = start_session_(deck_id, request)
                response = redirect('flashcards:study', sessionId=session)
                response.set_cookie(f'session_{deck_id}', session)
            return response
    return redirect('flashcards:deck', deck_id=deck_id)

def study_card(request, sessionId):
    session = get_object_or_404(Session, name=sessionId)
    if request.method == 'POST':
        form = StudyForm(data=request.POST)
        if form.is_valid():
            good = form.cleaned_data['good']
            used_card = int(form.cleaned_data['card'])
            if used_card or used_card == 0:
                session.last_index = used_card
                session.last_card = session.cards[used_card]
                session.last_good = (good == 'true')
                session.save()
    return redirect('flashcards:study', sessionId=sessionId)

@login_required
def newdeck(request):
    if request.method != 'POST':
        form = DeckForm()
    else:
        form = DeckForm(data=request.POST)
        if form.is_valid():
            new_deck = form.save(commit=False)
            new_deck.owner = request.user
            new_deck.save()
        return redirect('flashcards:deck', deck_id=new_deck.id)
    context = {
        'form': form, 
        'submit_text': 'Add', 
        'title': 'Add a new deck', 
        'focus': 'id_name'
    }
    return render(request, 'flashcards/newdeck.html', context)

@login_required
def newcard(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    check_obj_owner_(request, deck)
    if request.method != 'POST':
        form = CardForm()
    else:
        form = CardForm(data=request.POST)
        if form.is_valid():
            new_card = form.save(commit=False)
            new_card.deck = deck
            new_card.deck_index = len(deck.card_set.all()) + 1
            new_card.save()
        return redirect('flashcards:newcard', deck_id=deck_id)
    context = {
        'form': form, 
        'deck': deck, 
        'title': f'Add a new card', 
        'submit_text': 'Add', 
        'focus': 'id_front'
    }
    return render(request, 'flashcards/newcard.html', context)

@login_required
def upload_csv(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    check_obj_owner_(request, deck)
    errors = None
    if request.method != 'POST':
        form = CSVForm()
    else:
        form = CSVForm(request.POST, request.FILES)
        csv_file = request.FILES.get('file')
        if csv_file.size <= 2000000:
            if csv_file.content_type == 'text/csv':
                csv_file = csv_file.read().decode('utf-8')
                csv_file = csv_file.strip().split('\n')
                csv_file = list(csv.reader(csv_file))
                for card in csv_file:
                    if len(card) == 2:
                        if card[0] and card[1]: 
                            new_card = create_card_(
                                front=card[0],
                                back=card[1],
                                deck=deck,
                                deck_index=(len(deck.card_set.all()) + 1)
                            )
                            if new_card: new_card.save()
                    else:
                        errors = 'Invalid rows'
                if not errors:
                    return redirect('flashcards:deck', deck_id=deck_id)
            else: errors = 'Incorrect file type'
        else: errors = 'File too large'
    context = {'form': form, 'deck': deck, 'errors': errors}
    return render(request, 'flashcards/csv.html', context)

@login_required
def rename(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    check_obj_owner_(request, deck)
    if request.method != 'POST':
        form = DeckForm(instance=deck)
    else:
        form = DeckForm(instance=deck, data=request.POST)
        if form.is_valid():
            form.save()
        return redirect('flashcards:deck', deck_id=deck_id)
    context = {
        'form': form, 
        'deck': deck, 
        'title': 'Rename deck', 
        'submit_text': 'Rename', 
        'focus': 'id_name'
    }
    return render(request, 'flashcards/rename.html', context)

@login_required
def editcard(request, deck_id, deck_index):
    card = get_object_or_404(Card, deck_id=deck_id, deck_index=deck_index)
    deck = card.deck
    my_decks = [
        (d, 'selected' if d == deck else '')
        for d in deck.owner.deck_set.all()
    ]
    check_obj_owner_(request, deck)
    if request.method != 'POST':
        form = CardForm(instance=card)
    else:
        form = CardForm(instance=card, data=request.POST)
        if form.is_valid():
            form.save()
        return redirect('flashcards:cards', deck_id=deck.id)
    context = {
        'form': form, 
        'card': card, 
        'deck': deck, 
        'my_decks': my_decks, 
        'title': 'Edit card', 
        'submit_text': 'Done', 
        'focus': 'id_front'
    }
    return render(request, 'flashcards/editcard.html', context)

@login_required
def deletedeck(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    check_obj_owner_(request, deck)
    if request.method == 'POST':
        deck.delete()
        return redirect('flashcards:decks')
    context = {'deck': deck}
    return render(request, 'flashcards/deletedeck.html', context)

@login_required
def deletecard(request, deck_id, deck_index):
    card = get_object_or_404(Card, deck_id=deck_id, deck_index=deck_index)
    deck = card.deck
    check_obj_owner_(request, deck)
    if request.method == 'POST':
        card.delete()
        for c in deck.card_set.order_by('deck_index')[card.deck_index:]:
            c.deck_index -= 1
        if deck.card_set.count() > 0:
            return redirect('flashcards:cards', deck_id=deck.id)
        else:
            return redirect('flashcards:deck', deck_id=deck_id)
    context = {'card': card, 'deck': deck}
    return render(request, 'flashcards/deletecard.html', context)

@login_required
def get_share_link(request, deck_id):
    deck = get_object_or_404(Deck, id=deck_id)
    check_obj_owner_(request, deck)
    if request.method == 'POST':
        link_txt = random_seq_()
        deck.share_link = link_txt
        deck.save()
        return redirect('flashcards:share', deck_id=deck_id, share_link=link_txt)
    else:
        return redirect('flashcards:deck', deck_id=deck_id)

@login_required
def check_card_front(request, deck_id):
    deck = Deck.objects.get(id=deck_id)
    check_obj_owner_(request, deck)
    unique = True
    card_front = request.GET['f']
    if Card.objects.filter(deck_id=deck_id, front=card_front).exists():
         unique = False
    return JsonResponse({
        'unique': unique
    })
