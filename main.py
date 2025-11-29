from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, constr
from datetime import datetime

app = FastAPI(
    title="API para Fila de Atendimento",
    version="1.0"
)


class ClienteEntrada(BaseModel):
    nome: constr(min_length=1, max_length=20)
    # O campo nome é obrigatório e deve ter no máximo 20 caracteres;
    tipo: constr(min_length=1, max_length=1, pattern="^(N|P)$")
    # O campo tipo de atendimento só aceita 1 caractere (N ou P);


fila = []


def atualizar_posicoes():
    for i, cliente in enumerate(fila, start=1):
        cliente["posicao"] = i


# Crie o endpoint GET /fila
# Exibir a posição na fila, o nome e a data de chegada de cada cliente não atendido que está na fila.
@app.get("/fila")
def listar_fila():
    if len(fila) == 0:
        return {}   # Caso não exista ninguém na fila o endpoint deve retornar um JSON vazio e o status 200.

    return fila

# Crie o endpoint GET /fila/:id
# Retornar os dados do cliente (posição na fila, o nome e a data de chegada) na posição (id) da fila.
@app.get("/fila/{id}")
def obter_cliente(id: int):
    if id < 1 or id > len(fila):
        raise HTTPException(status_code=404, detail="Não existe cliente nessa posição.") 
        # Se não tiver um pessoa na posição especificada no id da rota deve ser retornado o status 404 
        # e uma mensagem informativa no JSON de retorno;
    return fila[id - 1]


# Crie o endpoint POST /fila
# adicionar um novo cliente na fila, informando seu nome e se o atendimento é normal (N) ou prioritário (P). 
# Será identificada sua posição na fila, sua data de entrada e o campo atendido será setado como FALSE.
@app.post("/fila")
def adicionar_cliente(dados: ClienteEntrada):

    cliente = {
        "posicao": 0,
        "nome": dados.nome,
        "tipo": dados.tipo,
        "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "atendido": False
    }

    # PRIORITÁRIO entra na frente dos normais
    if dados.tipo == "P":
        # encontra a primeira posição onde estão os não prioritários
        indice = 0
        while indice < len(fila) and fila[indice]["tipo"] == "P":
            indice += 1
        fila.insert(indice, cliente)
    else:
        # atendimento normal entra no fim
        fila.append(cliente)

    # Chama a função de atualizar posições
    atualizar_posicoes()
    return cliente


# Crie o endpoint PUT /fila
@app.put("/fila")
def atender():
    if len(fila) == 0:
        return {"mensagem": "Fila vazia."}

    # Caso o cliente esteja na posição 1 ele será atualizado para a posição 0 e o campo atendido será setado para TRUE.
    cliente = fila[0]
    cliente["posicao"] = 0
    cliente["atendido"] = True

    # remove da fila
    fila.pop(0)

    # Será atualizada a posição de cada pessoa que está na fila (-1);
    # Chama a função de atualizar posições
    atualizar_posicoes()

    return {"mensagem": "Cliente atendido.", "cliente": cliente}


# Crie o endpoint DELETE /fila/:id
@app.delete("/fila/{id}")
def remover(id: int):

    if id < 1 or id > len(fila):
        raise HTTPException(status_code=404, detail="Cliente não encontrado nessa posição.")
        # Caso o cliente não seja localizado na posição especificada no id da rota deve ser retornado o status 404 e 
        # uma mensagem informativa no JSON de retorno;

    # Remove o cliente indicado no id da fila e atualiza a posição dos demais clientes.
    removido = fila.pop(id - 1)
    atualizar_posicoes()

    return {"mensagem": "Cliente removido.", "cliente": removido}
