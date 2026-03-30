from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Annotazione, Appuntamento, Profilo


class RegistrazioneForm(UserCreationForm):
    nome         = forms.CharField(max_length=100, label='Nome')
    cognome      = forms.CharField(max_length=100, label='Cognome')
    email        = forms.EmailField(required=True, label='Email')
    data_nascita = forms.DateField(
        label='Data di nascita',
        widget=forms.DateInput(attrs={'type': 'date'})
    )

    class Meta:
        model  = User
        fields = ['nome', 'cognome', 'email', 'data_nascita', 'password1', 'password2']

    def clean(self):
        cleaned_data = super().clean()
        nome         = cleaned_data.get('nome', '').strip()
        cognome      = cleaned_data.get('cognome', '').strip()
        data_nascita = cleaned_data.get('data_nascita')

        if nome and cognome:
            # Cerca profili con stesso nome e cognome (case-insensitive)
            profili_stesso_nome = Profilo.objects.filter(
                nome__iexact=nome,
                cognome__iexact=cognome
            )

            if profili_stesso_nome.exists():
                # Esiste già qualcuno con quel nome e cognome
                # Controlla anche la data di nascita
                if data_nascita:
                    profilo_doppio = profili_stesso_nome.filter(
                        data_nascita=data_nascita
                    )
                    if profilo_doppio.exists():
                        raise forms.ValidationError(
                            "Esiste già un account con questo nome, cognome "
                            "e data di nascita. Hai già un profilo?"
                        )
                else:
                    raise forms.ValidationError(
                        "Esiste già un account con questo nome e cognome. "
                        "Se sei già registrato, accedi con le tue credenziali."
                    )

        return cleaned_data

    def save(self, commit=True):
        # Salva l'utente User con username generato da nome+cognome
        utente = super().save(commit=False)
        nome    = self.cleaned_data['nome'].strip()
        cognome = self.cleaned_data['cognome'].strip()

        # Genera username automatico: mario.rossi, mario.rossi2, mario.rossi3...
        base_username = f"{nome.lower()}.{cognome.lower()}"
        username      = base_username
        contatore     = 2
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{contatore}"
            contatore += 1

        utente.username = username
        utente.email    = self.cleaned_data['email']

        if commit:
            utente.save()
            # Salva nome, cognome e data_nascita nel Profilo
            # Il segnale ha già creato il Profilo vuoto, aggiorniamo i campi
            profilo = utente.profilo
            profilo.nome         = nome
            profilo.cognome      = cognome
            profilo.data_nascita = self.cleaned_data['data_nascita']
            profilo.save()

        return utente


class ProfiloForm(forms.ModelForm):
    class Meta:
        model  = Profilo
        fields = ['altezza', 'peso_inizio', 'obiettivo']
        widgets = {
            'obiettivo':    forms.Textarea(attrs={'rows': 3,'placeholder': 'Descrivi il tuo obiettivo...'}),
            'altezza': forms.NumberInput(attrs={'placeholder': 'es. 175'}),
        }


class AnnotazioneForm(forms.ModelForm):
    class Meta:
        model  = Annotazione
        fields = ['testo']
        widgets = {
            'testo': forms.Textarea(attrs={
                         'rows': 4,
                         'placeholder': 'Scrivi una nota...'
                     }),
        }


class AppuntamentoForm(forms.ModelForm):
    class Meta:
        model  = Appuntamento
        fields = ['nome', 'email', 'data', 'messaggio']

        labels = {
            'nome': 'Nome',
            'email': 'Indirizzo Email',
            'data': 'Giorno preferito per la visita',
            'messaggio': 'Note o motivo della richiesta',
        }

        widgets = {
            'data':      forms.DateInput(attrs={'type': 'date'}),

            'messaggio': forms.Textarea(attrs={'rows': 3}),
        }