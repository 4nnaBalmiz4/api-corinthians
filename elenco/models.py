from django.db import models


class Jogador(models.Model):
    TIMES = [
        ("masculino", "Masculino"),
        ("feminino", "Feminino"),
    ]

    nome = models.CharField(max_length=100)
    posicao = models.CharField(max_length=50)
    numero = models.IntegerField()
    titular = models.BooleanField(default=True)
    time = models.CharField(max_length=10, choices=TIMES, default="masculino")

    def __str__(self):
        return f"{self.nome} ({self.time})"