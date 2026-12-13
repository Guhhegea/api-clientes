from datetime import date, datetime
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(
    title="API de Clientes",
    description="API para cadastro e gerenciamento de clientes de um estabelecimento.",
    version="1.0.0",
)

# "Banco de dados" em memória
clientes: list[dict] = []
proximo_id: int = 1


# ---------- Modelos ----------
class ClienteEntrada(BaseModel):
    nome: str = Field(..., min_length=1, max_length=20, description="Nome (obrigatório, até 20 caracteres)")
    email: EmailStr
    telefone: str
    data_nascimento: date
    vip: str = Field("N", pattern="^[SN]$", description="Apenas 1 caractere: S ou N")


class ClienteSaida(ClienteEntrada):
    id: int
    data_cadastro: datetime


# ---------- Funções auxiliares ----------
def buscar_cliente(cliente_id: int) -> Optional[dict]:
    for c in clientes:
        if c["id"] == cliente_id:
            return c
    return None


def nao_encontrado(cliente_id: int) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail=f"Cliente com id {cliente_id} não foi encontrado.",
    )


# ---------- Endpoints ----------
@app.get("/clientes", response_model=list[ClienteSaida])
def listar_clientes():
    # Lista vazia é devolvida como [] com status 200
    return clientes


@app.get("/cliente/{cliente_id}", response_model=ClienteSaida)
def obter_cliente(cliente_id: int):
    cliente = buscar_cliente(cliente_id)
    if cliente is None:
        raise nao_encontrado(cliente_id)
    return cliente


@app.post("/cliente", response_model=ClienteSaida, status_code=201)
def criar_cliente(dados: ClienteEntrada):
    global proximo_id
    novo = {
        "id": proximo_id,
        **dados.model_dump(),
        "data_cadastro": datetime.now(),
    }
    clientes.append(novo)
    proximo_id += 1
    return novo


@app.put("/cliente/{cliente_id}", response_model=ClienteSaida)
def atualizar_cliente(cliente_id: int, dados: ClienteEntrada):
    cliente = buscar_cliente(cliente_id)
    if cliente is None:
        raise nao_encontrado(cliente_id)
    cliente.update(dados.model_dump())
    return cliente


@app.delete("/cliente/{cliente_id}")
def remover_cliente(cliente_id: int):
    cliente = buscar_cliente(cliente_id)
    if cliente is None:
        raise nao_encontrado(cliente_id)
    clientes.remove(cliente)
    return {"mensagem": f"Cliente {cliente_id} removido com sucesso."}
