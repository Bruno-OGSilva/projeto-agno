# Agente de PDF

Chat que responde perguntas sobre o relatório trimestral 2T25 da Grendene. O agente busca as respostas no PDF (RAG), guarda memórias do usuário e mostra a resposta em tempo real.

O projeto tem duas partes, publicadas como dois serviços separados:

| Serviço | Arquivo | O que faz |
| --- | --- | --- |
| API | `deploy/exemplo2.py` | Agente [Agno](https://docs.agno.com) servido com AgentOS (FastAPI) |
| Interface | `deploy/exemplo4.py` | Chat em [Streamlit](https://streamlit.io) que consome a API |

A API usa um modelo da OpenAI, o ChromaDB para indexar o PDF e o SQLite para sessões e memórias.

## Rodando localmente

Requisitos: Python 3.13, [uv](https://docs.astral.sh/uv/) e uma chave da OpenAI.

1. Instale as dependências:

   ```bash
   uv sync
   ```

2. Crie um arquivo `.env` na raiz do projeto:

   ```
   OPENAI_API_KEY=sua-chave
   ```

3. Inicie a API na porta 7777:

   ```bash
   uv run uvicorn exemplo2:app --app-dir deploy --port 7777
   ```

   Na primeira execução, o PDF é baixado e indexado, o que pode demorar um pouco. A documentação da API fica em http://localhost:7777/docs.

4. Em `deploy/exemplo4.py`, aponte a interface para a API local. Sem essa troca, ela usa a API publicada no Render:

   ```python
   ENDPOINT = f"http://localhost:7777/agents/{AGENT_ID}/runs"
   ```

   Não faça commit dessa alteração, pois o deploy usa a URL do Render.

5. Em outro terminal, inicie a interface:

   ```bash
   uv run streamlit run deploy/exemplo4.py
   ```

   Acesse http://localhost:8501.

## Deploy no Render

Crie dois **Web Services** a partir deste repositório, ambos com a linguagem Python 3 e o Root Directory em branco. Publique a API primeiro, porque a interface precisa da URL dela.

### 1. API

| Campo | Valor |
| --- | --- |
| Build Command | `uv sync --frozen` |
| Start Command | `uv run uvicorn exemplo2:app --app-dir deploy --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |
| Variável de ambiente | `OPENAI_API_KEY` |

Quando o deploy terminar, abra `https://<sua-api>.onrender.com/agents`. O agente `agente-de-pdf` deve aparecer na lista.

### 2. Interface

A interface já aponta para a API publicada, em `deploy/exemplo4.py`. Se a URL da sua API for outra, altere esta linha e faça o commit antes do deploy:

```python
ENDPOINT = f"https://projeto-agno-api.onrender.com/agents/{AGENT_ID}/runs"
```

| Campo | Valor |
| --- | --- |
| Build Command | `uv sync --frozen` |
| Start Command | `uv run streamlit run deploy/exemplo4.py --server.address 0.0.0.0 --server.port $PORT --server.headless true` |

### Pontos de atenção

- **Dados temporários:** o banco e o índice do PDF ficam em `tmp/`, e o disco padrão do Render é apagado a cada deploy ou reinício. Sem um disco persistente, as memórias são perdidas e o PDF é indexado de novo. Para mantê-los, adicione um [Persistent Disk](https://render.com/docs/disks) (plano pago) à API, montado em `/opt/render/project/src/tmp`.
- **API sem autenticação:** quem tiver a URL pode usar o agente e gerar custos na sua conta da OpenAI. Defina um limite de gastos na OpenAI antes de divulgar o link.

## Outros arquivos

O restante do repositório é material de estudo e não faz parte do deploy:

- `aula3/`: introdução ao FastAPI
- `deploy/exemplo1.py`: o agente em uma API FastAPI própria, sem AgentOS
- `deploy/exemplo3.py`: cliente de terminal para a API
- `agent-ui/`: interface em Next.js para o AgentOS
