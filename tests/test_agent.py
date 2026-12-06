from langchain.messages import ToolMessage
from app.agent import executar_agente


def executar_cenario(pergunta: str):
    saida = executar_agente(pergunta)

    ferramentas = [
        mensagem
        for mensagem in saida["messages"]
        if isinstance(mensagem, ToolMessage)
    ]

    print("=" * 70)
    print("PERGUNTA:", pergunta)

    print("\nFERRAMENTAS EXECUTADAS:", len(ferramentas))

    for ferramenta in ferramentas:
        print("\nFerramenta:", ferramenta.name)
        print("Retorno:", ferramenta.content)

    print("\nRESPOSTA FINAL:")
    print(saida["messages"][-1].content)
    print("=" * 70)


if __name__ == "__main__":
    print("\nT01 - PRODUTO EXISTENTE")
    executar_cenario(
        "Como está o estoque do produto PRD-001?"
    )

    print("\nT02 - PRODUTO INEXISTENTE")
    executar_cenario(
        "Como está o estoque do produto PRD-999?"
    )

    print("\nT03 - PERGUNTA CONCEITUAL")
    executar_cenario(
        "Qual é a diferença entre estoque mínimo "
        "e estoque de segurança?"
    )