from django.core.mail import send_mail
from django.conf import settings


def invia_email_verifica(request, utente, token):
    link = request.build_absolute_uri(
        f'/verifica/{token.token}/'
    )
    send_mail(
        subject='Conferma la tua registrazione — Studio Nutrizionistico',
        message=(
            f'Ciao {utente.username},\n\n'
            f'Clicca il link qui sotto per attivare il tuo account:\n\n'
            f'{link}\n\n'
            f'Se non hai richiesto la registrazione, ignora questa email.\n\n'
            f'Studio Nutrizionistico'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[utente.email],
    )