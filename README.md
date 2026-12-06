# StockInsight AI

Agente de inteligência artificial para consulta e análise de estoque de produtos, desenvolvido com Python, LLM, LangGraph, FastAPI e integração com n8n.

Projeto avaliativo do curso de Agentes de IA — Formação IA.

## 1. Problema e objetivo

O acompanhamento dos níveis de estoque é importante para evitar a indisponibilidade de produtos e identificar necessidades de reposição.

O StockInsight AI tem como objetivo facilitar esse acompanhamento por meio de um agente capaz de interpretar solicitações em linguagem natural, consultar informações de uma API de estoque e apresentar análises fundamentadas nos dados obtidos.

A aplicação permite identificar produtos com estoque normal, baixo ou esgotado, calcular déficits em relação ao estoque mínimo e responder a perguntas conceituais sobre gestão de estoque.

A solução foi desenvolvida como um protótipo funcional, priorizando a compreensão da arquitetura, a confiabilidade das respostas e o controle da execução do agente.

## 2. Funcionalidades

- Consulta de produtos por código, nome ou categoria.
- Análise individual e geral do estoque.
- Identificação de produtos com estoque baixo ou esgotado.
- Cálculo do déficit em relação ao estoque mínimo.
- Respostas a perguntas conceituais sobre gestão de estoque.
- Tratamento de solicitações ambíguas e produtos inexistentes.
- Tratamento de falhas de comunicação e dados inválidos.
- Restrição de operações fora do escopo do agente.
- Interface HTTP disponibilizada por meio de FastAPI.
- Automação complementar integrada ao n8n.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Desenvolvimento da aplicação |
| LangChain | Integração com o LLM e definição das ferramentas |
| LangGraph | Orquestração e controle do fluxo do agente |
| OpenAI API | Modelo de linguagem |
| FastAPI | Interface HTTP da aplicação |
| Uvicorn | Servidor ASGI |
| HTTPX | Comunicação HTTP com a API de estoque |
| Pydantic | Validação de entradas e dados |
| python-dotenv | Carregamento das variáveis de ambiente |
| n8n | Automação complementar |
| Docker | Execução do n8n em container |
| Postman | Validação das requisições HTTP |
| unittest.mock | Simulação de falhas nos testes automatizados |
| uv | Gerenciamento do ambiente Python e das dependências |
| Git e GitHub | Versionamento do código-fonte |
| Trello | Planejamento e acompanhamento do desenvolvimento |

## 4. Arquitetura da aplicação

A aplicação utiliza o LangGraph como responsável pela orquestração principal do agente. O n8n atua como uma camada complementar de integração, sem substituir a lógica de decisão implementada em Python.

### 4.1. Arquitetura geral

```mermaid
flowchart TD
    U["Usuário / Cliente HTTP"]
    N["n8n - Webhook<br/>Porta 5678"]
    F["FastAPI - StockInsight AI<br/>Porta 8001"]
    G["LangGraph - Agente"]
    L["LLM - OpenAI"]
    T["Ferramentas Python"]
    A["API de estoque<br/>Porta 8000"]

    U <-->|HTTP| N
    U <-->|HTTP direto| F
    N <-->|POST /chat| F
    F <--> G
    G <--> L
    G <--> T
    T <-->|Consultas GET| A
```

A aplicação pode ser acessada diretamente por sua FastAPI ou por meio do webhook disponibilizado pelo n8n.

### 4.2. Fluxo de execução do LangGraph

```mermaid
flowchart TD
    S([START]) --> AG["Nó agente<br/>LLM + instruções"]
    AG --> D{"Solicitou ferramentas?"}
    D -->|Sim| T["Nó tools<br/>ToolNode"]
    T -->|ToolMessage| AG
    D -->|Não| E([END])
```

O grafo possui dois nós funcionais:

- **agente:** responsável por interpretar a solicitação, consultar o LLM e decidir se é necessário utilizar ferramentas.
- **tools:** responsável por executar as ferramentas solicitadas pelo LLM e retornar seus resultados ao estado compartilhado.

O estado é gerenciado por meio de `MessagesState`, que mantém as mensagens produzidas durante a execução.

A função `tools_condition` verifica se a resposta do LLM contém solicitações de ferramentas. Caso existam, o fluxo é direcionado ao nó `tools`. Caso contrário, a execução é encerrada.

Após a execução das ferramentas, seus resultados retornam ao nó `agente`, permitindo que o LLM formule uma resposta fundamentada nos dados obtidos.

A execução também possui um limite de recursão configurado em 10 etapas do grafo, evitando ciclos indefinidos.

## 5. Ferramentas e integração com a API de estoque

O agente utiliza a API simulada de estoque disponibilizada pelo professor:

[Repositório da API de estoque](https://github.com/wangsouza/api-estoque)

A API fornece dados fictícios de produtos, quantidades disponíveis, níveis mínimos de estoque e cenários simulados de falha.

Foram implementadas duas ferramentas Python:

| Ferramenta | Parâmetros | Finalidade |
|---|---|---|
| `consultar_estoque` | `codigo: str` | Consultar e analisar um produto específico |
| `listar_estoque` | Nenhum | Consultar e analisar todos os produtos cadastrados |

As ferramentas utilizam exclusivamente operações de consulta.

| Método | Endpoint da API de estoque | Finalidade |
|---|---|---|
| GET | `/produtos/{codigo}` | Consultar um produto pelo código |
| GET | `/produtos` | Listar os produtos cadastrados |

A comunicação HTTP e a validação dos dados estão centralizadas no módulo `stock_api.py`.

O módulo `tools.py` concentra as ferramentas, as regras de análise de estoque e o tratamento das falhas previsíveis.

### 5.1. Regras de análise

A classificação da situação do estoque é realizada deterministicamente em Python, sem depender de cálculos ou interpretações do LLM.

| Situação | Condição |
|---|---|
| Esgotado | Quantidade atual igual a zero |
| Baixo | Quantidade atual maior que zero e inferior ao estoque mínimo |
| Normal | Quantidade atual maior que zero e igual ou superior ao estoque mínimo |

O déficit representa a quantidade necessária para atingir o estoque mínimo:

```python
deficit = max(0, estoque_minimo - quantidade_atual)
```

Na análise geral, também são calculadas as quantidades de produtos em cada situação e o total de produtos que exigem atenção.

O LLM é responsável pela interpretação das solicitações, seleção das ferramentas e comunicação dos resultados, enquanto os cálculos e as regras de negócio permanecem sob controle do código Python.

## 6. Estrutura do projeto

```text
stockinsight-ai/
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── llm.py
│   ├── main.py
│   ├── schemas.py
│   ├── stock_api.py
│   └── tools.py
├── evidencias/
│   ├── README.md
│   ├── n8n_execucao.png
│   ├── n8n_postman.png
│   ├── testes_api.txt
│   ├── testes_complementares.txt
│   ├── testes_obrigatorios.txt
│   └── testes_tools.txt
├── n8n/
│   └── stockinsight_workflow.json
├── tests/
│   ├── test_agent.py
│   ├── test_agent_complementar.py
│   ├── test_api.py
│   └── test_tools.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Responsabilidades dos módulos

| Arquivo | Responsabilidade |
|---|---|
| `app/agent.py` | Instruções, construção e execução do grafo |
| `app/llm.py` | Configuração do modelo de linguagem |
| `app/main.py` | Endpoints e tratamento de falhas da FastAPI |
| `app/schemas.py` | Modelos de entrada e saída da aplicação |
| `app/stock_api.py` | Comunicação HTTP e validação dos dados de estoque |
| `app/tools.py` | Ferramentas, regras de negócio e tratamento de erros |

## 7. Instalação e configuração

### 7.1. Pré-requisitos

- Git.
- Python 3.12.
- uv.
- Chave de API da OpenAI com acesso ao modelo configurado.
- Docker Desktop, para execução do n8n.
- Postman ou outro cliente HTTP, opcionalmente.

O ambiente de desenvolvimento e validação utilizado foi Windows, com PowerShell e Visual Studio Code.

### 7.2. Clonar o repositório

```powershell
git clone https://github.com/MrParma936/stockinsight-ai.git
cd stockinsight-ai
```

### 7.3. Criar o ambiente virtual

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\Activate.ps1
```

### 7.4. Instalar as dependências

```powershell
uv pip install -r requirements.txt
uv pip check
```

### 7.5. Configurar as variáveis de ambiente

Criar o arquivo `.env` a partir do modelo disponibilizado:

```powershell
Copy-Item .env.example .env
```

Configurar seu conteúdo:

```dotenv
OPENAI_API_KEY=your_api_key_here
CHAT_MODEL=openai:gpt-6-luna
STOCK_API_URL=http://127.0.0.1:8000
```

Substituir `your_api_key_here` por uma chave válida da OpenAI.

O modelo indicado corresponde ao utilizado durante o desenvolvimento. Sua utilização depende da disponibilidade e das permissões da conta configurada.

O arquivo `.env` está protegido pelo `.gitignore` e não deve ser versionado.

## 8. Execução da aplicação

### 8.1. Iniciar a API de estoque

A API de estoque deve ser instalada em um diretório independente do StockInsight AI.

```powershell
git clone https://github.com/wangsouza/api-estoque.git
cd api-estoque
uv venv --python 3.12 --seed
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

A documentação interativa estará disponível em:

http://127.0.0.1:8000/docs

Para informações adicionais sobre a API, consultar a documentação de seu repositório oficial.

### 8.2. Iniciar o StockInsight AI

Em outro terminal, acessar o diretório do StockInsight AI, ativar seu ambiente virtual e executar:

```powershell
uvicorn app.main:app --reload --port 8001
```

A documentação interativa estará disponível em:

http://127.0.0.1:8001/docs

### 8.3. Endpoints da aplicação

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/health` | Verificar se a aplicação está em execução |
| POST | `/chat` | Enviar uma solicitação ao agente |

### 8.4. Exemplo de utilização

Enviar uma requisição POST para:

```text
http://127.0.0.1:8001/chat
```

Corpo da requisição:

```json
{
    "pergunta": "Como está o estoque do produto PRD-001?"
}
```

Exemplo de resposta:

```json
{
    "resposta": "O produto PRD-001 — Mouse sem fio está com estoque baixo. Quantidade atual: 5 unidades. Estoque mínimo: 10 unidades. Déficit: 5 unidades."
}
```

O conteúdo textual pode variar entre execuções, preservando os dados obtidos pela ferramenta.

Outros exemplos de solicitações:

- Quais produtos estão com estoque baixo ou esgotado?
- Como está o estoque da Webcam Full HD?
- Como está o estoque do cabo?
- Qual é a diferença entre estoque mínimo e estoque de segurança?

## 9. Integração com n8n

O workflow **StockInsight AI - Relatório de Estoque** permite receber solicitações por meio de um webhook, encaminhá-las à aplicação Python e devolver o resultado ao solicitante.

A versão do n8n utilizada durante a validação foi a 3.4.4.

### 9.1. Iniciar o n8n

Com o Docker Desktop em execução, criar um volume para persistência dos dados:

```powershell
docker volume create stockinsight-n8n-data
```

Criar e iniciar o container:

```powershell
docker run -d --name stockinsight-n8n -p 127.0.0.1:5678:5678 -v stockinsight-n8n-data:/home/node/.n8n docker.n8n.io/n8nio/n8n:3.4.4
```

O mapeamento da porta restringe o acesso publicado pelo Docker à interface local.

Caso o container já tenha sido criado e esteja parado, basta executar:

```powershell
docker start stockinsight-n8n
```

Acessar a interface do n8n em:

http://localhost:5678

No primeiro acesso, realizar a configuração da conta local.

### 9.2. Importar o workflow

O arquivo exportado está disponível em:

[stockinsight_workflow.json](n8n/stockinsight_workflow.json)

Na interface do n8n:

1. Criar um workflow.
2. Importar o arquivo JSON disponibilizado no repositório.
3. Conferir as configurações dos nós.
4. Salvar e publicar o workflow.

### 9.3. Estrutura do workflow

```mermaid
flowchart LR
    W["Webhook"] --> E["Edit Fields"]
    E --> H["HTTP Request"]
    H --> R["Respond to Webhook"]
```

| Nó | Responsabilidade |
|---|---|
| Webhook | Receber a solicitação HTTP |
| Edit Fields | Extrair o campo `pergunta` |
| HTTP Request | Encaminhar a pergunta ao StockInsight AI |
| Respond to Webhook | Retornar a resposta ao solicitante |

O nó HTTP Request utiliza o endereço:

```text
http://host.docker.internal:8001/chat
```

O hostname `host.docker.internal` permite que o container do n8n acesse a aplicação Python executada no sistema hospedeiro, na configuração Docker Desktop utilizada neste projeto.

Em outros ambientes Docker, a configuração de rede poderá exigir adaptações.

### 9.4. Executar o workflow

Com a API de estoque, o StockInsight AI e o n8n em execução, enviar uma requisição POST para:

```text
http://localhost:5678/webhook/stockinsight-chat
```

Corpo da requisição:

```json
{
    "pergunta": "Quais produtos estão com estoque baixo ou esgotado?"
}
```

O workflow encaminhará a solicitação ao agente e retornará a resposta produzida pela aplicação.

A lógica de decisão, o gerenciamento do estado e a execução das ferramentas permanecem sob responsabilidade do LangGraph.

## 10. Confiabilidade e segurança

A aplicação incorpora os seguintes mecanismos:

- Validação das solicitações recebidas pela FastAPI.
- Limitação do tamanho das perguntas a 2.000 caracteres.
- Validação do formato dos códigos de produtos.
- Validação dos dados retornados pela API de estoque com Pydantic.
- Tratamento de produtos inexistentes, erros HTTP, timeout, falhas de comunicação e dados inválidos.
- Tempo limite de 10 segundos nas consultas HTTP à API de estoque.
- Limite de recursão do LangGraph para evitar execuções indefinidas.
- Tratamento de falhas relacionadas ao provedor do LLM.
- Registro interno de exceções por meio de logging.
- Proteção das credenciais por variáveis de ambiente.
- Instruções para manter o agente dentro de seu escopo de atuação.
- Ferramentas restritas a operações de leitura.

O agente não possui ferramentas capazes de cadastrar, alterar ou excluir registros de estoque. Dessa forma, operações de modificação não estão disponíveis, mesmo diante de solicitações do usuário.

## 11. Testes e evidências

Foram executados 12 cenários planejados, incluindo grupos de testes automatizados, totalizando 17 verificações individuais.

| Grupo | Verificações | Aprovadas |
|---|---:|---:|
| Testes obrigatórios | 3 | 3 |
| Testes complementares do agente | 6 | 6 |
| Testes automatizados das ferramentas | 3 | 3 |
| Testes automatizados da FastAPI | 4 | 4 |
| Integração com n8n | 1 | 1 |
| **Total** | **17** | **17** |

Os três cenários obrigatórios contemplam:

- Consulta e análise de um produto existente.
- Tratamento de um produto inexistente.
- Resposta a uma pergunta conceitual sem utilização de ferramentas.

### Executar os testes

A partir da raiz do projeto, com o ambiente virtual ativado:

```powershell
python -m tests.test_agent
python -m tests.test_agent_complementar
python -m tests.test_tools
python -m tests.test_api
```

Os dois primeiros scripts realizam chamadas reais ao LLM e, quando necessário, à API de estoque.

Os dois últimos utilizam mocks para simular falhas, sem realizar chamadas reais aos serviços externos.

A documentação completa, incluindo entradas, resultados esperados, resultados observados, instruções de reprodução e evidências, está disponível em:

**[Documentação dos testes e evidências](evidencias/README.md)**

## 12. Limitações

- A aplicação utiliza uma API simulada com dados fictícios.
- As análises dependem da disponibilidade e da qualidade dos dados retornados pela API.
- O funcionamento do agente depende de um serviço externo de modelo de linguagem.
- As respostas textuais do LLM podem variar entre execuções.
- As solicitações são processadas independentemente, sem memória persistente entre requisições.
- A análise por nome ou categoria utiliza a listagem dos produtos cadastrados, abordagem adequada à base reduzida utilizada no projeto.
- O agente não realiza previsões de demanda nem recomendações de compra baseadas em históricos de consumo.
- As instruções do LLM não garantem proteção absoluta contra manipulações de prompt.
- Os endpoints da aplicação e o webhook não possuem mecanismos próprios de autenticação.
- A solução foi desenvolvida e validada em ambiente local, sem implantação em produção ou testes de carga.

## 13. Considerações finais

O StockInsight AI demonstra a integração entre modelos de linguagem, ferramentas Python, APIs HTTP e automações externas, mantendo o controle principal da execução no LangGraph.

A separação entre interpretação das solicitações, regras de negócio, comunicação com serviços externos e orquestração contribui para uma arquitetura organizada, compreensível e verificável.

Os resultados obtidos nos testes demonstram o funcionamento da solução nos cenários avaliados, respeitando as restrições e os objetivos definidos para o projeto.
