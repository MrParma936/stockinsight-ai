import httpx
from unittest.mock import patch
from app.tools import consultar_estoque


def test_timeout():
    with patch(
        "app.stock_api.httpx.get",
        side_effect=httpx.TimeoutException("Timeout simulado")
    ):
        resultado = consultar_estoque.invoke(
            {"codigo": "PRD-001"}
        )

        assert resultado["ok"] is False
        assert resultado["erro"] == "timeout"

        print(resultado)

def test_dados_invalidos():
    resposta_simulada = httpx.Response(
        status_code=200,
        request=httpx.Request(
            "GET", "http://localhost:8000/produtos/PRD-001"
        ),
        json={
            "codigo": "PRD-001",
            "nome": "Mouse sem fio",
            "categoria": "Periféricos",
            "quantidade_atual": -5,
            "estoque_minimo": 10,
            "unidade": "un"
        }
    )

    with patch(
        "app.stock_api.httpx.get",
        return_value=resposta_simulada
    ):
        resultado = consultar_estoque.invoke(
            {"codigo": "PRD-001"}
        )

        assert resultado["ok"] is False
        assert resultado["erro"] == "dados_invalidos"

        print(resultado)

def test_json_malformado():
    resposta_simulada = httpx.Response(
        status_code=200,
        request=httpx.Request(
            "GET", "http://localhost:8000/produtos/PRD-001"
        ),
        content='{"codigo": "PRD-001",',
        headers={"Content-Type": "application/json"}
    )

    with patch(
        "app.stock_api.httpx.get",
        return_value=resposta_simulada
    ):
        resultado = consultar_estoque.invoke(
            {"codigo": "PRD-001"}
        )

        assert resultado["ok"] is False
        assert resultado["erro"] == "dados_invalidos"

        print(resultado)

if __name__ == "__main__":
    test_timeout()
    print("Teste de timeout aprovado.")

    test_dados_invalidos()
    print("Teste de dados inválidos aprovado.")

    test_json_malformado()
    print("Teste de JSON malformado aprovado.")