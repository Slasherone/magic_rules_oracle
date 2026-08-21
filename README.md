# 🎴 MTG Rules Oracle

> Assistente inteligente especializado nas **Regras Abrangentes de Magic: The Gathering**, baseado em **RAG (Retrieval-Augmented Generation)**, que responde perguntas em linguagem natural usando exclusivamente o documento oficial de regras como fonte de conhecimento.

**MTG Rules Oracle** é uma aplicação web full-stack que transforma as Comprehensive Rules — um documento oficial com centenas de páginas — em um assistente conversacional capaz de recuperar os trechos relevantes e gerar respostas fundamentadas, sempre acompanhadas das fontes consultadas.

---

## 🚀 Acesso à aplicação

O projeto está implantado na **Oracle Cloud Infrastructure (OCI)** e disponível publicamente em:

```
https://magic-rules.duckdns.org
```

O acesso por HTTP é redirecionado automaticamente para HTTPS. Para execução local, siga as instruções da seção [💻 Como executar](#️-como-executar).

---

## 🎯 Objetivo

Facilitar a consulta às regras oficiais de Magic: The Gathering.

Em vez de navegar manualmente por um PDF extenso, o jogador pode perguntar diretamente:

```
Como funciona a pilha de habilidades?
```

ou:

```
Quantos jogadores participam de uma partida normal?
```

O sistema realiza uma busca semântica nas Regras Oficiais, recupera os trechos mais relevantes e utiliza esse contexto para gerar uma resposta fundamentada. Além da resposta, a interface apresenta as **fontes consultadas** (página e regra/seção do documento).

---

## 💡 Problema

As *Magic: The Gathering Comprehensive Rules* são extensas, escritas em inglês técnico e organizadas por numeração de seções e regras — o que torna a consulta manual lenta, especialmente para jogadores menos experientes ou para dúvidas específicas de interação entre mecânicas.

O MTG Rules Oracle centraliza essa experiência em uma interface conversacional capaz de:

- 📚 consultar exclusivamente as Regras Oficiais;
- 🔎 realizar busca semântica (independentemente do idioma da pergunta);
- 🧠 recuperar os trechos mais relevantes do documento;
- 🤖 gerar respostas contextualizadas e diretas;
- 📖 apresentar as fontes utilizadas;
- 🛡️ evitar respostas sem fundamentação documental.

---

## ✨ Funcionalidades

Funcionalidades implementadas no código atual:

- 💬 interface de chat em linguagem natural (HTML, CSS e JavaScript puros);
- ❓ perguntas sugeridas na tela inicial e na barra lateral;
- 🔄 reescrita automática da pergunta em múltiplas queries de busca em inglês (multi-query retrieval);
- 🤖 respostas geradas apenas com base nos trechos recuperados do documento;
- 📑 renderização de markdown nas respostas (negrito, itálico, listas, títulos, citações e código inline) com sanitização contra XSS;
- 🏷️ selo de estado da resposta: **Resposta baseada nas regras oficiais** (grounded) ou **Informação não encontrada no documento** (limite do conhecimento);
- 🚧 caixa destacada de "Limite do Conhecimento" quando a informação não é encontrada;
- 📚 lista expansível de fontes consultadas (página e regra/seção);
- ⏳ indicador animado de processamento ("Consultando as regras");
- 🗑️ limpeza da conversa;
- 📱 layout responsivo com barra lateral retrátil;
- ♿ suporte a `prefers-reduced-motion`, atributos ARIA e foco visível;
- 🩺 endpoint de health check indicando se a base vetorial está pronta.

---

## 🧠 Arquitetura

O projeto é dividido em **backend Python/FastAPI** e **frontend estático HTML/CSS/JavaScript**, servidos pelo mesmo processo.

```mermaid
flowchart TD
    U["👤 Usuário"] --> FE["🖥️ Frontend<br/>HTML + CSS + JS"]
    FE -->|"POST /api/ask"| API["⚡ FastAPI"]
    API --> QR["✍️ Query Rewriter<br/>LLM Groq (qwen/qwen3.6-27b)<br/>3 queries em inglês + original"]
    QR --> RT["🔎 Retriever<br/>busca por similaridade (k=8 por query)"]
    RT --> VS[("🗄️ ChromaDB<br/>vectorstore/")]
    VS --> CT["📝 Deduplicação e<br/>formatação do contexto<br/>(máx. 17 trechos)"]
    CT --> GP["📜 GROUNDING_PROMPT<br/>responda apenas com o contexto"]
    GP --> LLM["🤖 LLM Groq<br/>qwen/qwen3.6-27b (temperature=0)"]
    LLM --> PP["🧹 strip_thinking()<br/>remove blocos &lt;think&gt;"]
    PP --> IR{"⚠️ is_refusal()?"}
    API -->|"retriever.invoke(pergunta)"| RT2["🔎 Busca de fontes (k=8)"]
    RT2 --> RS["📖 sources: página + regra/seção"]
    IR -->|"answer + is_refusal + sources"| FE
    RS --> FE
    FE --> U
```

### Componentes

| Componente | Arquivo | Responsabilidade |
|---|---|---|
| API | `backend/main.py` | Endpoints REST, ciclo de vida, servir o frontend |
| Cadeia RAG | `backend/src/agent/chain.py` | Prompt de grounding, contexto e geração |
| Query Rewriter | `backend/src/retrieval/query_rewriter.py` | Reescrita da pergunta em 3 queries em inglês |
| Retriever | `backend/src/retrieval/retriever.py` | Carregamento do ChromaDB e busca por similaridade |
| Utilitários | `backend/src/utils/text.py`, `config.py` | Limpeza de `<think>`, detecção de recusa, caminhos |
| Frontend | `frontend/` | Interface, chamadas de API e renderização |

---

## 🔄 Como funciona o RAG

RAG significa **Retrieval-Augmented Generation** (Geração Aumentada por Recuperação). O pipeline implementado funciona assim:

### 1. 📥 Documento e ingestão

As regras oficiais estão armazenadas em `data/MagicCompRules_20260807.pdf`.

O índice vetorial foi gerado pelo **pipeline de ingestão do projeto de origem** (`magic_rag_chatbot`), que serviu de base para este projeto — a origem do banco é verificável: os dois repositórios contêm vectorstores idênticos, com os mesmos **877 vetores**, mesmos metadados e mesmos conteúdos. O processo implementado em `src/ingestion/` do projeto de origem é:

| Etapa | Implementação |
|---|---|
| **Carregamento** | `PyPDFLoader` (langchain-community + pypdf), página a página |
| **Limpeza** | normalização de linhas e colapso de 3+ quebras em 2 |
| **Divisão em chunks** | janelas de **1500 caracteres** com sobreposição de **200**, quebrando preferencialmente em fim de parágrafo (`\n\n`) |
| **Metadados** | extração por regex dos números de seção (`100. General`) e sub-regras (`100.1.`) do texto; gravação de `page`, `source`, `section_number`, `section_title` e `rule_numbers` |
| **Embeddings** | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (vetores de 384 dimensões) |
| **Armazenamento** | `Chroma.from_documents()` com persistência em diretório |

Resultado verificado no índice incluído neste projeto: coleção `langchain` com **877 chunks** do documento `MagicCompRules_20260807.pdf`.

> O script de ingestão não faz parte deste repositório — ele pertence ao projeto base. Em tempo de consulta, este projeto apenas carrega o ChromaDB existente (`src/retrieval/retriever.py`) e utiliza os metadados gravados nos chunks (`page`, `rule_numbers`, `section_number`, `section_title`).

### 2. 🧮 Embeddings

Os trechos foram vetorizados com o modelo multilíngue:

```
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

via `HuggingFaceEmbeddings` (langchain-huggingface), carregado em `src/retrieval/retriever.py`.

### 3. 🗄️ Armazenamento

Os vetores ficam persistidos no **ChromaDB** em `vectorstore/`, carregado automaticamente no startup do backend (`lifespan` do FastAPI), desde que o diretório exista.

### 4. ❓ Pergunta

O usuário envia a pergunta via `POST /api/ask`.

### 5. ✍️ Reescrita da pergunta

Um primeiro LLM (mesmo modelo Groq, `temperature=0`) gera **exatamente 3 queries de busca em inglês** (5–10 palavras, terminologia precisa de MTG, descrevendo causa e consequência). A pergunta original é acrescentada ao conjunto.

### 6. 🔎 Busca semântica multi-query

Cada query é executada no retriever (`search_type="similarity"`, `k=8`). Os resultados são **deduplicados** (chave: página + início do conteúdo) e truncados em **no máximo 17 trechos**.

### 7. 📝 Construção do contexto

Cada trecho é formatado com seus metadados, por exemplo:

```
--- Trecho 10 [Regras: 104.3a] (página 283) ---
conteúdo do trecho...
```

A referência usa `[Regras: X]` quando há `rule_numbers`, ou `[Seção N: Título]` quando há `section_number`.

### 8. 🤖 Geração

O `GROUNDING_PROMPT` instrui o modelo a responder **apenas com o contexto fornecido**, citar as regras/seções sempre que possível, indicar informações parciais e usar a frase fixa de recusa quando o contexto não contiver a informação. A saída passa por `strip_thinking()` para remover eventuais blocos `<think>` do modelo.

### 9. 📖 Fontes

Em paralelo, uma **segunda busca independente** (`retriever.invoke(pergunta)` com a pergunta original, `k=8`) alimenta o painel de fontes da interface com página e regra/seção de cada resultado.

---

## 🛡️ Controle contra alucinações

O projeto combina três mecanismos, todos presentes no código:

1. **Prompt de grounding** (`src/agent/chain.py`): o modelo recebe instruções explícitas para não utilizar conhecimento externo, não inventar regras e declarar quando a informação não foi encontrada, com a frase padronizada:

   > "Não encontrei informações suficientes no documento de regras fornecido para responder a essa pergunta."

2. **Detecção de recusa** (`src/utils/text.py`): a função `is_refusal()` classifica a resposta verificando sinais como *"não encontrei"*, *"insuficientes"* e *"escopo deste documento"*. O resultado vai para o campo `is_refusal` da API e define o selo exibido:

   - ✅ **GROUNDED RESPONSE** — "Resposta baseada nas regras oficiais";
   - ⚠️ **KNOWLEDGE BOUNDARY** — "Informação não encontrada no documento".

3. **Contexto exclusivo**: o prompt só recebe trechos recuperados do documento oficial; nenhuma outra fonte é apresentada ao modelo.

Assim, quando a informação necessária não está na base, o agente informa que não encontrou informação suficiente em vez de inventar uma resposta.

---

## 🛠️ Tecnologias

| Tecnologia | Utilização |
|---|---|
| **Python** | Linguagem do backend |
| **FastAPI** | API REST e servidor do frontend estático |
| **Uvicorn** | Servidor ASGI |
| **LangChain** | Orquestração do pipeline RAG (`langchain-core`) |
| **langchain-groq** | Integração com o LLM via Groq |
| **langchain-chroma / chromadb** | Banco de dados vetorial |
| **langchain-huggingface / sentence-transformers** | Geração de embeddings |
| **langchain-community** | Ecossistema LangChain; `PyPDFLoader` usado na ingestão |
| **Groq — `qwen/qwen3.6-27b`** | Modelo generativo (respostas e reescrita de queries), `temperature=0` |
| **sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2** | Modelo de embeddings multilíngue |
| **pypdf** | Leitura do PDF das regras (via `PyPDFLoader`, na ingestão) |
| **python-dotenv** | Carregamento de variáveis de ambiente |
| **Pydantic** | Validação do corpo das requisições |
| **HTML5 / CSS3 / JavaScript** | Frontend (sem frameworks) |
| **Nginx** | Reverse proxy em produção |
| **systemd** | Gerenciamento do serviço em produção (reinício automático, inicialização no boot) |
| **Let's Encrypt / Certbot** | Certificado HTTPS |

---

## 📚 Base de Conhecimento

A única fonte de conhecimento do assistente é:

**Magic: The Gathering Comprehensive Rules — edição de 07/08/2026**

- 📄 Arquivo local: `data/MagicCompRules_20260807.pdf`
- 🌐 Fonte oficial: [PDF das Regras Abrangentes 2026-08-07](https://media.wizards.com/2026/downloads/MagicCompRules%2020260807.pdf)
- 🗄️ Índice vetorial pré-construído: `vectorstore/` (ChromaDB)

O assistente **não recomenda decks ou estratégias**, **não interpreta regras ambíguas** e está limitado à extração de texto do PDF.

---

## 💻 Como executar

### Pré-requisitos

- Python 3.10+ (o código usa sintaxe `str | Path`) — compatível com Linux, incluindo ARM64
- Uma conta [Groq](https://groq.com) com API key
- O diretório `vectorstore/` presente no projeto (já incluído, gerado pelo pipeline de ingestão do projeto base; sem ele o `/api/ask` não funciona)

### 1. Clonar o repositório

```powershell
git clone https://github.com/Slasherone/magic_rules_oracle
cd magic_rules_oracle
```

### 2. Criar e ativar ambiente virtual

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependências

```powershell
pip install -r backend/requirements.txt
```

### 4. Configurar variáveis de ambiente

Crie um arquivo `.env` na **raiz do projeto**:

```
GROQ_API_KEY=sua_chave_aqui
```

### 5. Inicializar o backend

Na raiz do projeto:

```powershell
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

No startup, o `lifespan` carrega automaticamente o ChromaDB e a cadeia RAG. O log deve exibir `RAG chain loaded.`

> Para desenvolvimento, acrescente a flag `--reload`. Em produção, execute sem ela.

> Os caminhos de `data/`, `vectorstore/` e `frontend/` são resolvidos a partir da localização dos arquivos do projeto (`src/utils/config.py`), não do diretório corrente — o servidor funciona executado a partir da raiz ou por um serviço (systemd etc.) com qualquer `WorkingDirectory`.

### 6. Acessar a aplicação

- 🖥️ Aplicação: `http://127.0.0.1:8000`
- 📘 Documentação interativa (Swagger): `http://127.0.0.1:8000/docs`

> O frontend é servido pelo próprio FastAPI — não há processo separado nem build de frontend.

> Se o `vectorstore/` estiver ausente, o servidor inicia normalmente, mas `/api/health` retorna `vectorstore_ready: false` e o `/api/ask` responde que o backend não foi inicializado.

---

## ☁️ Deploy e hospedagem

A aplicação está implantada em uma máquina virtual **Ubuntu** na **Oracle Cloud Infrastructure (OCI)**, em execução contínua.

| Componente | Descrição |
|---|---|
| **Servidor de aplicação** | FastAPI + Uvicorn |
| **Serviço systemd** | `magic-rules.service`, com reinicialização automática em caso de falha e inicialização automática no boot da VM |
| **Reverse proxy** | Nginx — recebe as requisições HTTP/HTTPS e as encaminha internamente para a aplicação |
| **Certificado TLS** | Let's Encrypt via Certbot |
| **Domínio** | [DuckDNS](https://www.duckdns.org/), apontando para a instância |

Fluxo das requisições:

```text
INTERNET
   ↓
magic-rules.duckdns.org
   ↓
Nginx
   ↓
FastAPI
   ↓
Vectorstore / Groq
```

> O frontend é servido pelo próprio FastAPI; o Nginx atua apenas como reverse proxy.

---

## 🔐 Variáveis de ambiente

Arquivo `.env` na raiz do projeto (carregado por `load_dotenv` em `backend/main.py`):

| Variável | Finalidade | Obrigatória |
|---|---|---|
| `GROQ_API_KEY` | Autenticação na API da Groq (LLM de resposta e reescrita de queries) | ✅ Sim |
| `ALLOWED_ORIGINS` | Origens extras liberadas por CORS em produção (ex.: `https://app.dominio.com,https://www.dominio.com`). Localhost/127.0.0.1 em qualquer porta já é aceito sem configuração | ❌ Opcional |

Em produção, defina `GROQ_API_KEY` diretamente como variável de ambiente do serviço. O arquivo `.env` é um fallback de conveniência para desenvolvimento local — variáveis de ambiente reais têm precedência.

Nunca versione o `.env` nem publique chaves reais no código, README ou commits.

---

## 💬 Exemplos de perguntas

Perguntas compatíveis com a base utilizada (algumas também aparecem nas sugestões da interface):

- Quantos jogadores participam de uma partida normal?
- O que é a Zona de Comando?
- Como funciona a pilha de habilidades?
- O que é uma carta de permanente?
- Como é determinado o vencedor em multiplayer?
- O que é Mana?
- Como funciona a prioridade entre jogadores?

Perguntas fora do escopo do documento (estratégias, preços, lore, cartas específicas fora das regras) tendem a receber o aviso de limite do conhecimento.

---

## 📝 Exemplos de respostas

Respostas reais obtidas executando a aplicação.

### ✅ Resposta fundamentada

**Pergunta:**

```
O que é Mana?
```

**Resposta:**

> Com base no contexto fornecido, **Mana** é definida como o recurso principal no jogo. Ele é gasto para pagar custos, geralmente ao conjurar feitiços e ativar habilidades.
>
> **Referências:**
>
> - **Trecho 10 (página 283):** "Mana The primary resource in the game. It is spent to pay costs, usually when casting spells and activating abilities."
> - **Trecho 8 (página 12):** indica que a mana é produzida pelos efeitos de habilidades de mana, feitiços ou outras habilidades, e que quando um efeito instrui um jogador a adicionar mana, essa mana vai para o *mana pool* do jogador.

**Estado:** ✅ Resposta baseada nas regras oficiais (`is_refusal: false`), com painel de fontes consultadas (páginas do documento).

### 🚫 Resposta fora do conhecimento

**Pergunta:**

```
Quantas cartas existem em um pacote de booster do Magic?
```

**Resposta:**

> Não encontrei informações suficientes no documento de regras fornecido para responder a essa pergunta.
>
> Os trechos fornecidos mencionam que um *booster pack* é aberto durante um draft (regra 905.1a) e que os jogadores escolhem cartas desses pacotes, mas nenhum trecho especifica a quantidade exata de cartas contidas em um *booster pack*.

**Estado:** ⚠️ Informação não encontrada no documento (`is_refusal: true`) — a interface exibe a caixa **LIMITE DO CONHECIMENTO** e nenhuma informação não fundamentada é gerada.

---

## 📁 Estrutura do projeto

```
magic_rules_oracle/
├── backend/
│   ├── src/
│   │   ├── agent/
│   │   │   └── chain.py              # GROUNDING_PROMPT e cadeia RAG
│   │   ├── retrieval/
│   │   │   ├── query_rewriter.py     # Reescrita da pergunta em queries EN
│   │   │   └── retriever.py          # ChromaDB + embeddings + retriever
│   │   ├── utils/
│   │   │   ├── config.py             # Caminhos do projeto
│   │   │   └── text.py               # strip_thinking() e is_refusal()
│   │   └── __init__.py
│   ├── main.py                       # App FastAPI, endpoints e static files
│   └── requirements.txt
├── data/
│   └── MagicCompRules_20260807.pdf   # Documento oficial de regras
├── frontend/
│   ├── assets/
│   │   ├── icons/                    # Logotipos e ícones
│   │   └── wallpaper/                # Papel de parede da interface
│   ├── css/
│   │   ├── theme.css                 # Design system (cores, fontes, keyframes)
│   │   ├── components.css            # Componentes de UI
│   │   └── responsive.css            # Breakpoints e reduced-motion
│   ├── js/
│   │   ├── api.js                    # Cliente HTTP (timeout de 120 s)
│   │   ├── markdown.js               # Renderizador markdown seguro (anti-XSS)
│   │   ├── ui.js                     # Renderização de mensagens e estados
│   │   └── app.js                    # Controlador da aplicação
│   └── index.html
├── vectorstore/                      # ChromaDB pré-construído (~12,8 MB, 877 chunks)
│                                     # gerado pelo pipeline de ingestão do projeto base
└── .env                              # GROQ_API_KEY (não versionar)
```

---

## 🧪 Testes

Não há testes automatizados neste projeto. A validação foi feita manualmente: execução local do servidor, uso dos endpoints via interface e verificação visual da UI.

> Sugestões de testes futuros na seção [🔮 Melhorias futuras](#-melhorias-futuras).

---

## 🚧 Limitações

Limitações reais identificadas no código atual:

- **Sem script de ingestão neste repositório**: o pipeline de indexação pertence ao projeto base (`magic_rag_chatbot`) e foi o responsável por gerar o `vectorstore/` incluído aqui. Regenerar o índice (por exemplo, com um PDF atualizado) exige executar a ingestão no projeto de origem ou portar o pipeline para este repositório.
- **Fontes aproximadas**: o painel de fontes vem de uma segunda busca independente (com a pergunta original), podendo divergir dos trechos realmente usados no contexto da resposta.
- **Sem streaming**: a resposta chega completa ao final do processamento.
- **Recusa por heurística**: `is_refusal()` depende de palavras-chave fixas, o que pode falhar em formulações diferentes.
- **Sem histórico persistente**: a conversa vive apenas em memória no navegador.
- **CORS configurável por variável de ambiente**: produção exige definir `ALLOWED_ORIGINS` com os domínios do frontend; localhost é aceito automaticamente para desenvolvimento.
- **Dependência da extração de texto do PDF**: qualidade da resposta limitada pela ingestão realizada.
- **Sem CI ou containerização**.

---

## 🔮 Melhorias futuras

Funcionalidades **não implementadas** — plano de evolução coerente com o projeto:

- 🛠️ portar para este repositório o script de ingestão reproduzível (PDF → chunks → embeddings → ChromaDB), já existente no projeto base;
- 🌊 streaming das respostas (Server-Sent Events/WebSocket);
- 📊 avaliação automática das respostas e métricas de qualidade do RAG — o projeto base já contém uma suíte inicial (`scripts/evaluate.py` + conjunto de perguntas categorizadas com verificação de recusas esperadas) que pode ser aproveitada;
- 🔀 técnicas avançadas de retrieval (reranking, busca híbrida);
- 🔄 atualização automática da base quando nova versão das Comprehensive Rules for publicada;
- 📈 observabilidade e logs estruturados;
- 💾 histórico persistente de conversas;
- 🧪 suíte de testes automatizados (unitários e de integração da API);
- ☁️ containerização;
- 📚 suporte a novas fontes oficiais (por exemplo, Gatherer/oráculo de cartas).

---

## 📸 Screenshots

Capturas da interface em execução, incluídas no repositório em `docs/images/`.

**Tela inicial**

![Tela inicial do MTG Rules Oracle](docs/images/tela_inicial_app.png)

**Resposta fundamentada — com fontes consultadas**

![Exemplo de resposta fundamentada nas regras oficiais](docs/images/tela_pergunta_positivo.png)

**Limite do conhecimento — pergunta fora do escopo do documento**

![Exemplo de limite do conhecimento](docs/images/tela_pergunta_negativo.png)

---

## 🎴 Sobre o projeto

Este projeto demonstra, na prática, a integração de:

- **Inteligência Artificial Generativa** — LLM `qwen/qwen3.6-27b` via Groq gerando respostas em linguagem natural;
- **RAG** — pipeline completo de reescrita de queries, recuperação, construção de contexto e geração fundamentada;
- **Agentes de IA** — comportamento assistivo controlado por prompt de grounding e detecção de limites de conhecimento;
- **Processamento de documentos** — indexação vetorial das Comprehensive Rules com metadados de página, regra e seção;
- **Busca semântica** — embeddings multilíngues (`paraphrase-multilingual-MiniLM-L12-v2`) permitindo perguntas em português sobre um documento em inglês;
- **Desenvolvimento web** — frontend responsivo em HTML/CSS/JS puros consumindo uma API FastAPI.

Desenvolvido como projeto de estudo em Inteligência Artificial Generativa.

---

## 👨‍💻 Autor

**Ramon Cardoso**

---

## 📄 Licença

Este projeto não possui arquivo de licença. Todos os direitos sobre *Magic: The Gathering* e as Comprehensive Rules pertencem à **Wizards of the Coast**; o documento é utilizado aqui exclusivamente como base de conhecimento para fins educacionais.
