from langgraph.graph import StateGraph, MessagesState, START, END
from langchain.messages import SystemMessage

from app.llm import modelo

INSTRUCOES = """
Você é o StockInsight AI, um assistente especializado
em análise de estoque de produtos.

Seu objetivo é auxiliar o usuário na consulta de produtos,
na análise da disponibilidade e na identificação de
situações que exigem atenção.

Siga estas regras:
- Responda em português, de forma clara e objetiva.
- Utilize dados reais retornados pelas ferramentas disponíveis.
- Nunca invente produtos, códigos ou quantidades.
- Solicite esclarecimentos quando o pedido for ambíguo.
- Informe quando não possuir dados suficientes para responder.
- Responda perguntas conceituais sobre gestão de estoque.
- Não realize alterações nos registros de estoque.
- Recuse educadamente solicitações fora do seu escopo.
"""

def agente_node(state: MessagesState):
    resposta = modelo.invoke([
        SystemMessage(content=INSTRUCOES),
        *state["messages"]
    ])

    return {"messages": [resposta]}

builder = StateGraph(MessagesState)

builder.add_node("agente", agente_node)

builder.add_edge(START, "agente")
builder.add_edge("agente", END)

grafo = builder.compile()

if __name__ == "__main__":
    saida = grafo.invoke({
        "messages": [
            ("user", "Qual é a importância do estoque mínimo?")
        ]
    })

    print(saida["messages"][-1].content)