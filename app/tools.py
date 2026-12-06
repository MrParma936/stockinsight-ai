from app.stock_api import Produto, consultar_produto
from langchain.tools import tool
from app.stock_api import (
    Produto,
    consultar_produto,
    listar_produtos,
    CodigoInvalidoError
)
import httpx
from pydantic import ValidationError
from json import JSONDecodeError

def analisar_estoque(produto: Produto) -> dict:
    if produto.quantidade_atual == 0:
        situacao = "esgotado"

    elif produto.quantidade_atual < produto.estoque_minimo:
        situacao = "baixo"

    else:
        situacao = "normal"

    deficit = max(
        0,
        produto.estoque_minimo - produto.quantidade_atual
    )

    return {
        **produto.model_dump(),
        "situacao": situacao,
        "deficit": deficit
    }

def tratar_erro(erro: Exception) -> dict:
    if isinstance(erro, CodigoInvalidoError):
        return {
            "ok": False,
            "erro": "codigo_invalido",
            "mensagem": str(erro)
        }

    if isinstance(erro, httpx.HTTPStatusError):
        status = erro.response.status_code

        if status == 404:
            return {
                "ok": False,
                "erro": "recurso_nao_encontrado",
                "mensagem": "Recurso não encontrado."
            }

        if status == 503:
            return {
                "ok": False,
                "erro": "servico_indisponivel",
                "mensagem": "Serviço temporariamente indisponível."
            }

        return {
            "ok": False,
            "erro": "erro_http",
            "mensagem": "A API retornou um erro durante a consulta.",
            "status_code": status
        }

    if isinstance(erro, httpx.TimeoutException):
        return {
            "ok": False,
            "erro": "timeout",
            "mensagem": "A API excedeu o tempo limite de resposta."
        }

    if isinstance(erro, httpx.RequestError):
        return {
            "ok": False,
            "erro": "falha_comunicacao",
            "mensagem": "Não foi possível comunicar-se com a API de estoque."
        }

    if isinstance(erro, (ValidationError, JSONDecodeError)):
        return {
            "ok": False,
            "erro": "dados_invalidos",
            "mensagem": "A API retornou dados em formato inválido."
        }

    raise erro

@tool
def consultar_estoque(codigo: str) -> dict:
    """
    Consulta e analisa o estoque de um produto pelo seu código.
    Utilize códigos no formato PRD-XXX, em que XXX são três dígitos.
    Retorna os dados do produto, a situação do estoque e o
    déficit de unidades em relação ao estoque mínimo.
    """
    try:
        produto = consultar_produto(codigo)

        return {
            "ok": True,
            **analisar_estoque(produto)
        }

    except (
        CodigoInvalidoError,
        httpx.HTTPStatusError,
        httpx.RequestError,
        ValidationError,
        JSONDecodeError
    ) as erro:
        resultado = tratar_erro(erro)

        if resultado["erro"] == "recurso_nao_encontrado":
            resultado["erro"] = "produto_nao_encontrado"
            resultado["mensagem"] = "Produto não encontrado."
            resultado["codigo"] = codigo

        return resultado

@tool
def listar_estoque() -> dict:
    """
    Consulta e analisa o estoque de todos os produtos cadastrados.
    Utilize para análises gerais de estoque, identificação de
    produtos com estoque baixo ou esgotado e consultas por nome
    ou categoria quando o código do produto não for informado.
    Não utilize esta ferramenta para consultas de produtos
    específicos quando nenhuma informação de identificação
    tiver sido fornecida.
    """
    try:
        resultado = listar_produtos()

        produtos_analisados = [
            analisar_estoque(produto)
            for produto in resultado.produtos
        ]

        resumo = {
            "normal": 0,
            "baixo": 0,
            "esgotado": 0
        }

        for produto in produtos_analisados:
            resumo[produto["situacao"]] += 1

        resumo["exigem_atencao"] = (
            resumo["baixo"] + resumo["esgotado"]
        )

        return {
            "ok": True,
            "total": resultado.total,
            "resumo": resumo,
            "produtos": produtos_analisados
        }

    except (
        httpx.HTTPStatusError,
        httpx.RequestError,
        ValidationError,
        JSONDecodeError
    ) as erro:
        return tratar_erro(erro)

if __name__ == "__main__":
    resultado = listar_estoque.invoke({})
    print(resultado)