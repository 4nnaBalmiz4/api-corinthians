from django.urls import path
from . import views

urlpatterns = [
    path("", views.pagina),
    path("escalacao/", views.escalacao),
    path("api/jogadores/", views.jogadores),
    path("api/jogadores/<int:id>/", views.jogador_detalhe),
]