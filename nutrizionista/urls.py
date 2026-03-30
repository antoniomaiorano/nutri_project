from django.urls import path
from . import views

urlpatterns = [
    # Pagine pubbliche
    path('',                              views.home,                name='home'),
    path('register/',                     views.register,            name='register'),
    path('register/ok/',                  views.register_ok,         name='register_ok'),
    path('verifica/<uuid:token>/',        views.verifica_email,      name='verifica_email'),
    path('login/',                        views.login_view,          name='login'),
    path('logout/',                       views.logout_view,         name='logout'),
    path('contatti/',                     views.contatti,            name='contatti'),
    path('contatti/ok/',                  views.contatti_ok,         name='contatti_ok'),

    # Pagine private (richiedono login)
    path('profilo/',                      views.profilo,             name='profilo'),
    path('progressi/',                    views.progressi,           name='progressi'),
    path('annotazioni/',                  views.annotazioni,         name='annotazioni'),
    path('annotazioni/elimina/<int:id>/', views.elimina_annotazione, name='elimina_annotazione'),
    path('piani/',                        views.piani_alimentari,    name='piani_alimentari'),
]