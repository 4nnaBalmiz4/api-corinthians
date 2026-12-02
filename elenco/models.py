from django.core.exceptions import ValidationError
from django.db import models

LIMITE_TITULARES = 11


class Jogador(models.Model):
    TIMES = [
        ("masculino", "Masculino"),
        ("feminino", "Feminino"),
    ]

    nome = models.CharField(max_length=100)
    posicao = models.CharField(max_length=50)
    numero = models.IntegerField()
    titular = models.BooleanField(default=False)  # todo jogador novo começa como reserva
    time = models.CharField(max_length=10, choices=TIMES, default="masculino")

    def __str__(self):
        return f"{self.nome} ({self.time})"

    @classmethod
    def numero_em_uso(cls, time, numero, ignorar_id=None):
        consulta = cls.objects.filter(time=time, numero=numero)
        if ignorar_id is not None:
            consulta = consulta.exclude(id=ignorar_id)
        return consulta.exists()

    @classmethod
    def limite_de_titulares_atingido(cls, time, ignorar_id=None):
        consulta = cls.objects.filter(time=time, titular=True)
        if ignorar_id is not None:
            consulta = consulta.exclude(id=ignorar_id)
        return consulta.count() >= LIMITE_TITULARES

    def clean(self):
        """Regras de negócio. A API e o admin usam este mesmo método."""
        anterior = Jogador.objects.filter(id=self.id).first() if self.id else None
        erros = {}

        # Número repetido no mesmo time (só confere se o número ou o time mudou)
        mudou = anterior is None or (anterior.numero, anterior.time) != (self.numero, self.time)
        if mudou and self.numero is not None and Jogador.numero_em_uso(self.time, self.numero, self.id):
            erros["numero"] = f"O número {self.numero} já está cadastrado no time {self.time}."

        # No máximo 11 titulares por time (só confere se o jogador está virando titular)
        ja_era_titular = anterior is not None and anterior.titular and anterior.time == self.time
        if self.titular and not ja_era_titular and Jogador.limite_de_titulares_atingido(self.time, self.id):
            erros["titular"] = (
                f"O time {self.time} já tem {LIMITE_TITULARES} titulares. "
                "Mande um titular para a reserva antes de escalar outro jogador."
            )

        if erros:
            raise ValidationError(erros)