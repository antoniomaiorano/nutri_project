
# Register your models here.

from django.contrib import admin
from .models import Profilo, PianoAlimentare, Progresso, Annotazione, Appuntamento, TokenVerifica


@admin.register(Profilo)
class ProfiloAdmin(admin.ModelAdmin):
    list_display  = ['utente', 'altezza', 'peso_inizio']
    search_fields = ['utente__username']


@admin.register(PianoAlimentare)
class PianoAlimentareAdmin(admin.ModelAdmin):
    list_display  = ['titolo', 'paziente', 'data_inizio', 'data_fine']
    list_filter   = ['data_inizio']
    search_fields = ['titolo', 'paziente__username']


@admin.register(Progresso)
class ProgressoAdmin(admin.ModelAdmin):
    list_display = ['paziente', 'data', 'peso']
    list_filter  = ['data']


@admin.register(Annotazione)
class AnnotazioneAdmin(admin.ModelAdmin):
    list_display = ['utente', 'creata_il']
    list_filter  = ['creata_il']


@admin.register(Appuntamento)
class AppuntamentoAdmin(admin.ModelAdmin):
    list_display  = ['nome', 'email', 'data', 'ora', 'creato_il']
    list_filter   = ['data']
    search_fields = ['nome', 'email']


@admin.register(TokenVerifica)
class TokenVerificaAdmin(admin.ModelAdmin):
    list_display = ['utente', 'token']
