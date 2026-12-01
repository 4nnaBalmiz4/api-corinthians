import json
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .models import Jogador

TIMES_VALIDOS = [valor for valor, nome in Jogador.TIMES]
POSICOES_VALIDAS = [
    "Goleiro(a)",
    "Zagueiro(a)",
    "Lateral",
    "Meio-Campista",
    "Atacante",
]
MSG_POSICAO = "O campo posicao deve ser: " + ", ".join(POSICOES_VALIDAS) + "."


def jogador_para_dict(jogador):
    return {
        "id": jogador.id,
        "nome": jogador.nome,
        "posicao": jogador.posicao,
        "numero": jogador.numero,
        "titular": jogador.titular,
        "time": jogador.time,
    }


@csrf_exempt
def jogadores(request):
    if request.method == "GET":
        consulta = Jogador.objects.all().order_by("numero")
        time = request.GET.get("time")
        if time:
            consulta = consulta.filter(time=time)
        lista = [jogador_para_dict(j) for j in consulta]
        return JsonResponse({"jogadores": lista})

    if request.method == "POST":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)

        for campo in ["nome", "posicao", "numero", "time"]:
            if not dados.get(campo):
                return JsonResponse(
                    {"erro": f"O campo {campo} é obrigatório."}, status=400
                )

        if dados["posicao"] not in POSICOES_VALIDAS:
            return JsonResponse({"erro": MSG_POSICAO}, status=400)

        if dados["time"] not in TIMES_VALIDOS:
            return JsonResponse(
                {"erro": "O campo time deve ser masculino ou feminino."},
                status=400,
            )

        try:
            numero = int(dados["numero"])
        except (ValueError, TypeError):
            return JsonResponse(
                {"erro": "O campo numero deve ser um número."}, status=400
            )

        jogador = Jogador.objects.create(
            nome=dados["nome"],
            posicao=dados["posicao"],
            numero=numero,
            time=dados["time"],
        )
        return JsonResponse(jogador_para_dict(jogador), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


@csrf_exempt
def jogador_detalhe(request, id):
    try:
        jogador = Jogador.objects.get(id=id)
    except Jogador.DoesNotExist:
        return JsonResponse({"erro": "Jogador não encontrado."}, status=404)

    if request.method == "GET":
        return JsonResponse(jogador_para_dict(jogador))

    if request.method == "PUT":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)

        if "nome" in dados and not str(dados["nome"]).strip():
            return JsonResponse({"erro": "O campo nome é obrigatório."}, status=400)

        try:
            numero = int(dados.get("numero", jogador.numero))
        except (ValueError, TypeError):
            return JsonResponse(
                {"erro": "O campo numero deve ser um número."}, status=400
            )

        posicao = dados.get("posicao", jogador.posicao)
        if "posicao" in dados and posicao not in POSICOES_VALIDAS:
            return JsonResponse({"erro": MSG_POSICAO}, status=400)

        time = dados.get("time", jogador.time)
        if time not in TIMES_VALIDOS:
            return JsonResponse(
                {"erro": "O campo time deve ser masculino ou feminino."},
                status=400,
            )

        jogador.nome = dados.get("nome", jogador.nome)
        jogador.posicao = posicao
        jogador.numero = numero
        jogador.titular = dados.get("titular", jogador.titular)
        jogador.time = time
        jogador.save()
        return JsonResponse(jogador_para_dict(jogador))

    if request.method == "DELETE":
        jogador.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


def pagina(request):
    return render(request, "elenco/index.html")

def escalacao(request):
    return render(request, "elenco/escalacao.html")