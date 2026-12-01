from django.contrib import admin
from .models import Jogador


@admin.register(Jogador)
class JogadorAdmin(admin.ModelAdmin):
    list_display = ("nome", "posicao", "numero", "titular", "time")
    list_filter = ("time", "titular")