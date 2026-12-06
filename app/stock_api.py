import os
import httpx
from dotenv import load_dotenv
import re
from pydantic import BaseModel, Field

load_dotenv()

STOCK_API_URL = os.environ["STOCK_API_URL"]

class CodigoInvalidoError(ValueError):
    pass

class Produto(BaseModel):
    codigo: str = Field(pattern=r"^PRD-[0-9]{3}$")
    nome: str = Field(min_length=1)
    categoria: str = Field(min_length=1)
    quantidade_atual: int = Field(ge=0, strict=True)
    estoque_minimo: int = Field(ge=0, strict=True)
    unidade: str = Field(min_length=1)

class ListaProdutos(BaseModel):
    total: int = Field(ge=0, strict=True)
    produtos: list[Produto]

def consultar_produto(codigo: str) -> Produto:
    codigo = codigo.strip().upper()

    if not re.fullmatch(r"PRD-[0-9]{3}", codigo):
        raise CodigoInvalidoError(
            "Código inválido. Utilize o formato PRD-XXX."
        )

    resposta = httpx.get(
        f"{STOCK_API_URL}/produtos/{codigo}",
        timeout=10.0
    )

    resposta.raise_for_status()

    return Produto.model_validate(resposta.json())

def listar_produtos() -> ListaProdutos:
    resposta = httpx.get(
        f"{STOCK_API_URL}/produtos",
        timeout=10.0
    )

    resposta.raise_for_status()

    return ListaProdutos.model_validate(resposta.json())

if __name__ == "__main__":
    resultado = listar_produtos()

    print("Total:", resultado.total)

    for produto in resultado.produtos:
        print(produto.codigo, produto.nome)