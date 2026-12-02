# API do Elenco do Corinthians

Trabalho final de Programação para Internet (UENP, Campus Luiz Meneghel).

**Autor:** Anna Laura Balmiza Soares

Projeto Django, feito com os recursos do próprio Django, sem bibliotecas extras para a API. Ele reúne:

- uma **API em JSON** para cadastrar os jogadores do Corinthians, dos times **masculino** e **feminino**;
- uma **página de cadastro** que consome a API com `fetch`;
- uma **tela de escalação**, em que o usuário escolhe uma formação tática e monta o time titular.

## Como rodar

Pré-requisito: Python 3 instalado.

1. `python -m venv venv`
2. `venv\Scripts\activate` (no Linux/macOS: `source venv/bin/activate`)
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py runserver`

Páginas disponíveis com o servidor rodando:

| Endereço | O que é |
|----------|---------|
| http://127.0.0.1:8000/ | Cadastro de jogadores (listar, cadastrar, editar, promover/mandar para reserva e excluir) |
| http://127.0.0.1:8000/escalacao/ | Montagem da escalação por formação tática |
| http://127.0.0.1:8000/admin/ | Painel administrativo do Django |

## Admin e dados de teste

- Usuário: `admin`
- Senha: `vaiCorinthians`

Os jogadores de teste (masculino e feminino) estão no arquivo **`db.sqlite3`**, que já vem no repositório. Ao rodar o `migrate`, nada é apagado.

## Rotas da API

| Método | URL | Descrição | Respostas |
|--------|-----|-----------|-----------|
| GET | `/api/jogadores/` | Lista todos os jogadores | 200 |
| GET | `/api/jogadores/?time=feminino` | Lista só um time (`masculino` ou `feminino`) | 200 |
| POST | `/api/jogadores/` | Cadastra um jogador (sempre como reserva) | 201, 400 |
| GET | `/api/jogadores/<id>/` | Busca um jogador pelo id | 200, 404 |
| PUT | `/api/jogadores/<id>/` | Altera nome, posição, número, time ou status de titular | 200, 400, 404 |
| DELETE | `/api/jogadores/<id>/` | Exclui um jogador | 204, 404 |

Qualquer outro método nessas URLs devolve **405**. As respostas são em JSON, exceto o DELETE, que devolve 204 sem conteúdo. Os erros têm o formato `{"erro": "mensagem"}`.

### Campos do jogador

| Campo | Tipo | Regra |
|-------|------|-------|
| `id` | inteiro | gerado automaticamente |
| `nome` | texto | obrigatório |
| `posicao` | texto | `Goleiro(a)`, `Zagueiro(a)`, `Lateral`, `Meio-Campista` ou `Atacante` |
| `numero` | inteiro | obrigatório; número da camisa |
| `titular` | verdadeiro/falso | começa sempre `false` (reserva) |
| `time` | texto | `masculino` ou `feminino` |

### Exemplos

Cadastrar (POST `/api/jogadores/`):

```json
{ "nome": "Memphis Depay", "posicao": "Atacante", "numero": 10, "time": "masculino" }
```

Resposta (201):

```json
{ "id": 1, "nome": "Memphis Depay", "posicao": "Atacante", "numero": 10, "titular": false, "time": "masculino" }
```

Promover a titular (PUT `/api/jogadores/1/`):

```json
{ "titular": true }
```

No PUT, o cliente envia só o que quer mudar. Os campos que não vierem mantêm o valor atual.

Pelo console do navegador (F12), com o servidor rodando:

```javascript
const r = await fetch("/api/jogadores/", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ nome: "Teste", posicao: "Goleiro(a)", numero: 1, time: "feminino" })
});
console.log(r.status, await r.json());
```

## Regras de negócio

Elas são validadas **no backend** (API e admin) e **na interface**, então valem mesmo quando a API é acessada diretamente.

1. **Todo jogador novo é reserva.** O POST cria sempre com `titular=false` e recusa (400) um cadastro com `titular: true`. No admin, o campo fica bloqueado no cadastro. Quem sai da escalação volta para a reserva.
2. **Número de camisa único por time.** Dois jogadores do mesmo time (masculino ou feminino) não podem ter o mesmo número. Times diferentes podem repetir o número. A API devolve 400 com a mensagem `O número 10 já está cadastrado no time masculino.`
3. **No máximo 11 titulares por time.** O PUT que tenta escalar um 12º titular devolve 400 com a mensagem `O time masculino já tem 11 titulares. Mande um titular para a reserva antes de escalar outro jogador.` A tela de escalação nunca passa de 11, e as substituições gravam primeiro quem sai e depois quem entra.
4. **Validações de dados.** Campos obrigatórios ausentes, JSON inválido, posição fora da lista, time inválido, número que não é número e `titular` que não é booleano devolvem 400. Um id que não existe devolve 404.

## Como funciona a escalação

- A escalação é gravada no banco pelo campo `titular`: quem está no campo é titular e quem não está é reserva. Ao recarregar a página, o time titular volta igual.
- Formações disponíveis: 4-3-3 (padrão), 4-4-2, 4-2-3-1, 4-2-4, 3-5-2, 5-3-2, 4-5-1 e 3-4-3. As posições são geradas dinamicamente a partir da formação escolhida, e o usuário não move jogadores livremente pelo campo.
- Cada posição aceita só jogadores compatíveis: goleiro em GOL, zagueiro em ZAG, lateral em LE/LD, meio-campista em VOL/MC/MEI/ME/MD e atacante em PE/PD/CA.
- A substituição é feita por cliques: escolha um reserva e depois a posição no campo, ou o contrário. O titular substituído volta para a reserva.
- Os botões **Desfazer**, **Tirar do campo** e **Completar escalação** (que preenche as vagas livres com reservas compatíveis, sem passar de 11) ajudam a montar o time.
- Se uma troca de formação deixar um titular sem vaga (por exemplo, o 3º atacante ao ir do 4-3-3 para o 4-4-2), ele volta para a reserva.
- Cada time (masculino e feminino) tem a sua própria escalação e formação.

## Estrutura do projeto

```
config/                    configurações do projeto Django (settings, urls)
elenco/
  models.py                model Jogador e regras de negócio
  views.py                 views da API e das páginas
  urls.py                  rotas
  admin.py                 configuração do admin
  migrations/              migrações do banco
  templates/elenco/
    index.html             página de cadastro (consome a API)
    escalacao.html         tela de escalação
db.sqlite3                 banco com os dados de teste
requirements.txt           dependências
manage.py
```

## Tecnologias

Python, Django, SQLite, HTML, CSS e JavaScript (`fetch`).

## Referências

Material de apoio: apostila "Criando e consumindo uma API com Django" (Prof. Tafarel Rocha da Silva) e documentação oficial do Django.
