# Agentic AI Demo (LangChain + FastAPI + DuckDB + FAISS)

Este repositorio demuestra un flujo **Agentic AI** (LLM + Tools reales):

- **analytics_api** (FastAPI + DuckDB): expone métricas y consultas SQL sobre CSV.
- **agent_service** (FastAPI + LangChain): un agente que usa tools para:
  - consultar métricas/SQL en `analytics_api`
  - buscar contexto local en `kb/` vía **RAG (FAISS)**

---

## 1) Requisitos

- Python 3.12+
- (Recomendado) Docker Desktop
- Para modo local sin pagar API: **Ollama** (LLM local)

---

## 2) Ejecutar con Docker

### 2.1 Configurar `.env` del agente 알려
Copia `agent_service/.env.example` a `agent_service/.env` y deja por ejemplo:

- `LLM_PROVIDER=ollama`
- `OLLAMA_MODEL=llama3.1`
- `OLLAMA_EMBED_MODEL=nomic-embed-text`
- `OLLAMA_BASE_URL=http://host.docker.internal:11434`  (con Docker Desktop)

> Nota: `host.docker.internal` permite que el contenedor se conecte al Ollama que corre en tu PC.

### 2.2 Levantar servicios
```bash
docker compose up --build

```

- Analytics API: http://127.0.0.1:8000/docs  
- Agent API: http://127.0.0.1:8001/docs  

## 3) Ejecutar sin Docker (2 terminales)

### Terminal A (analytics_api)
```bash
cd analytics_api
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Terminal B (agent_service)
```bash
cd agent_service
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8001
```

## 4) Ollama (sin pagar OpenAI)
Instala Ollama y luego:
```bash
ollama pull llama3.1
ollama pull nomic-embed-text
```

En `agent_service/.env` usa:
- `LLM_PROVIDER=ollama`
- `OLLAMA_MODEL=llama3.1`
- `OLLAMA_EMBED_MODEL=nomic-embed-text`

## 5) Probar el agente
5.1 Salud del agente

GET:

http://127.0.0.1:8001/salud

5.2 Salud de analítica

GET:

http://127.0.0.1:8000/salud

Body:
```json
{
  "message": "Dime cuántas filas y columnas tiene el dataset y dame 3 insights rápidos.",
  "ruta_dataset": "data/ventas_demo.csv",
  "mostrar_pasos": true
}

{
  "message": "Dame métricas básicas y luego el top 5 por ciudad sumando monto. Usa consulta_sql.",
  "ruta_dataset": "data/ventas_demo.csv",
  "mostrar_pasos": true
}

SQL esperado: 
SELECT ciudad, SUM(monto) AS total_monto
FROM t
GROUP BY ciudad
ORDER BY total_monto DESC
LIMIT 5;

```

## 6) Nota sobre OpenAI API
ChatGPT Plus es distinto a la API. Si más adelante quieres usar OpenAI en este demo, cambia:
- `LLM_PROVIDER=openai`
- agrega `OPENAI_API_KEY` en `.env`
