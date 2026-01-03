import logging

from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_community.chat_models import ChatOllama
from langchain_openai import ChatOpenAI

from .config import LLM_PROVIDER, OPENAI_API_KEY, OLLAMA_MODEL, OLLAMA_BASE_URL
from .tools_analytics import build_analytics_tools
from .tools_rag import rag_search

logger = logging.getLogger("agent")


def _build_llm():
    if LLM_PROVIDER == "openai":
        if not OPENAI_API_KEY:
            raise RuntimeError("LLM_PROVIDER=openai pero falta OPENAI_API_KEY")
        return ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key=OPENAI_API_KEY)

    return ChatOllama(model=OLLAMA_MODEL, temperature=0.2, base_url=OLLAMA_BASE_URL)


def build_agent():
    llm = _build_llm()
    tools = build_analytics_tools() + [rag_search]

    template = """
Eres un asistente de IA enfocado en analítica de datos y RAG.

Herramientas disponibles:
{tools}

REGLAS CRÍTICAS (ANTI-LOOP):
- Si en la pregunta aparece "Ruta del dataset: XXX", USA ESA RUTA EXACTA en el JSON (no inventes otra).
- Para preguntas de métricas del dataset: llama SOLO 1 VEZ a metricas_basicas o resumen_numerico (lo que aplique),
  y luego escribe Final INMEDIATAMENTE. NO repitas la misma herramienta.
- Máximo 2 llamadas de herramienta en total (por ejemplo: metricas_basicas + una consulta_sql). Luego Final.
- NUNCA escribas una Action después de "Final:".

REGLAS DE FORMATO:
- En "Action:" escribe SOLO el nombre exacto de la herramienta (sin comillas, sin backticks).
  Correcto: Action: metricas_basicas
  Incorrecto: Action: `metricas_basicas`
- En "Action Input:" SIEMPRE pasa JSON:
  - Si pide ruta_dataset:
    {{"ruta_dataset": "data/ventas_demo.csv"}}
  - Si pide sql:
    {{"ruta_dataset": "data/ventas_demo.csv", "sql": "SELECT COUNT(*) FROM t"}}

FORMATO (SIEMPRE):
Question: {input}
Thought: (breve)
Action: (una de: {tool_names})
Action Input: (JSON)
Observation: (resultado)
Final: respuesta final clara en español (bullets si aplica)

{agent_scratchpad}
""".strip()

    prompt = PromptTemplate.from_template(template)
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=False,
        return_intermediate_steps=True,
        handle_parsing_errors=True,

        # Lo importante:
        max_iterations=4,                 # suficiente para 1 tool + Final (y por si necesita 2 tools)
        early_stopping_method="force",    # en tu versión "generate" no está soportado
    )
