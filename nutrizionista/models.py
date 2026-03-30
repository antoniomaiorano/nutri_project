
# Create your models here.
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profilo(models.Model):
    utente       = models.OneToOneField(User, on_delete=models.CASCADE)
    nome         = models.CharField(max_length=100, blank=True)   
    cognome      = models.CharField(max_length=100, blank=True)
    data_nascita = models.DateField(null=True, blank=True)
    altezza      = models.FloatField(null=True, blank=True)   # cm
    peso_inizio  = models.FloatField(null=True, blank=True)   # kg
    obiettivo    = models.TextField(blank=True)

    def __str__(self):
        return f'Profilo di {self.utente.username}'


class PianoAlimentare(models.Model):
    paziente    = models.ForeignKey(User, on_delete=models.CASCADE)
    titolo      = models.CharField(max_length=200)
    descrizione = models.TextField()
    data_inizio = models.DateField()
    data_fine   = models.DateField(null=True, blank=True)

    def __str__(self):
        return f'{self.titolo} — {self.paziente.username}'


class Progresso(models.Model):
    paziente = models.ForeignKey(User, on_delete=models.CASCADE)
    data     = models.DateField()
    peso     = models.FloatField()   # kg
    note     = models.TextField(blank=True)

    def __str__(self):
        return f'{self.paziente.username} — {self.data} — {self.peso} kg'


class Annotazione(models.Model):
    utente    = models.ForeignKey(User, on_delete=models.CASCADE)
    testo     = models.TextField()
    creata_il = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Nota di {self.utente.username} del {self.creata_il:%d/%m/%Y}'


class Appuntamento(models.Model):
    nome      = models.CharField(max_length=100)
    email     = models.EmailField()
    data      = models.DateField()
    ora       = models.TimeField()
    messaggio = models.TextField(blank=True)
    creato_il = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.nome} — {self.data} {self.ora}'


# EXTRA — token univoco per la verifica email
class TokenVerifica(models.Model):
    utente = models.OneToOneField(User, on_delete=models.CASCADE)
    token  = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    def __str__(self):
        return f'Token di {self.utente.username}'


# EXTRA — segnale: crea Profilo vuoto ad ogni nuova registrazione
@receiver(post_save, sender=User)
def crea_profilo(sender, instance, created, **kwargs):
    if created:
        Profilo.objects.create(utente=instance)