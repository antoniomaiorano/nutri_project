
# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from .models import PianoAlimentare, Progresso, Annotazione, TokenVerifica
from .forms import RegistrazioneForm, AnnotazioneForm, AppuntamentoForm, ProfiloForm
from .utils import invia_email_verifica
from django.contrib import messages


# ── PAGINE PUBBLICHE ──────────────────────────────────────────────────────────

def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == 'POST':
        form = RegistrazioneForm(request.POST)
        if form.is_valid():
            utente = form.save(commit=False)   # non salva ancora
            utente.is_active = False           # account inattivo
            utente.save()                      # ora salva
            profilo = utente.profilo
            profilo.nome         = form.cleaned_data['nome']
            profilo.cognome      = form.cleaned_data['cognome']
            profilo.data_nascita = form.cleaned_data['data_nascita']
            profilo.save()
            token = TokenVerifica.objects.create(utente=utente)
            invia_email_verifica(request, utente, token)
            return redirect('register_ok')
    else:
        form = RegistrazioneForm()
    return render(request, 'register.html', {'form': form})


def register_ok(request):
    return render(request, 'register_ok.html')


def verifica_email(request, token):
    token_obj = get_object_or_404(TokenVerifica, token=token)
    utente = token_obj.utente
    utente.is_active = True   # attiva l'account
    utente.save()
    token_obj.delete()        # token non serve più
    return redirect('login')


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('profilo')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


def contatti(request):
    if request.method == 'POST':
        form = AppuntamentoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('contatti_ok')
    else:
        form = AppuntamentoForm()
    return render(request, 'nutrizionista/contatti.html', {'form': form})


def contatti_ok(request):
    return render(request, 'nutrizionista/contatti_ok.html')

def verifica_email(request, token):
    try:
        token_obj = TokenVerifica.objects.get(token=token)
        utente = token_obj.utente
        
        # 1. Attivazione
        utente.is_active = True
        utente.save()
        
        # 2. Eliminiamo il token (già usato)
        token_obj.delete()
        
        # 3. Messaggio di successo ESPLICITO col nome utente
        messages.success(
            request, 
            f"Ottimo {utente.first_name}! Il tuo account è attivo. "
            f"Ricorda che il tuo username per l'accesso è: {utente.username}"
        )
        
    except TokenVerifica.DoesNotExist:
        # Se il token non esiste (magari è già stato attivato)
        messages.warning(request, "Questo link di attivazione non è più valido o l'account è già attivo.")
    
    return redirect('login')


# ── PAGINE PRIVATE ────────────────────────────────────────────────────────────

@login_required
def profilo(request):
    profilo = request.user.profilo      # esiste sempre grazie al segnale
    piani   = PianoAlimentare.objects.filter(paziente=request.user)
    if request.method == 'POST':
        form = ProfiloForm(request.POST, instance=profilo)
        if form.is_valid():
            form.save()
            return redirect('profilo')
    else:
        form = ProfiloForm(instance=profilo)  # precompila con dati esistenti
    return render(request, 'nutrizionista/profilo.html', {
        'piani': piani, 'form': form, 'profilo': profilo,
    })


@login_required
def progressi(request):
    lista = Progresso.objects.filter(paziente=request.user).order_by('-data')
    return render(request, 'nutrizionista/progressi.html', {'progressi': lista})


@login_required
def annotazioni(request):
    if request.method == 'POST':
        form = AnnotazioneForm(request.POST)
        if form.is_valid():
            nota = form.save(commit=False)
            nota.utente = request.user   # collega la nota all'utente
            nota.save()
            return redirect('annotazioni')
    else:
        form = AnnotazioneForm()
    lista = Annotazione.objects.filter(utente=request.user).order_by('-creata_il')
    return render(request, 'nutrizionista/annotazioni.html', {
        'form': form, 'annotazioni': lista
    })


@login_required
def elimina_annotazione(request, id):
    Annotazione.objects.filter(id=id, utente=request.user).delete()
    return redirect('annotazioni')

@login_required
def piani_alimentari(request):
    # Recupera solo i piani assegnati all'utente che sta guardando la pagina
    piani = PianoAlimentare.objects.filter(paziente=request.user).order_by('-data_inizio')
    return render(request, 'nutrizionista/piani.html', {'piani': piani})