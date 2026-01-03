import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .logging_config import configurar_logging
from .schemas import ChatRequest, ChatResponse
from .agent import build_agent
from .tools_rag import init_vectorstore

configurar_logging()
logger = logging.getLogger("agent_service")

app = FastAPI(
    title="Agentic Analytics Assistant (LangChain)",
    version="1.0.0",
    description="Agente que usa tools para consultar una API de Analítica (FastAPI + DuckDB) y un RAG local (FAISS).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_executor = None

@app.on_event("startup")
def startup():
    global agent_executor
    init_vectorstore()
    agent_executor = build_agent()
    logger.info("Agent service listo.")

@app.get("/salud", tags=["Sistema"])
def salud():
    return {"estado": "ok", "servicio": "agent_service"}

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(req: ChatRequest):
    if agent_executor is None:
        raise HTTPException(status_code=500, detail="Agente no inicializado")

    user_input = req.message
    if req.ruta_dataset:
        user_input += f"\n\nRuta del dataset: {req.ruta_dataset}"

    try:
        result = await agent_executor.ainvoke({"input": user_input})
        answer = result.get("output", "")

        pasos = None
        if req.mostrar_pasos:
            pasos = []
            for step in result.get("intermediate_steps", []):
                tool_call, tool_out = step
                pasos.append({
                    "tool": getattr(tool_call, "tool", "unknown"),
                    "tool_input": getattr(tool_call, "tool_input", {}),
                    "tool_output_preview": str(tool_out)[:800],
                })

        return ChatResponse(answer=answer, pasos=pasos)
    except Exception as e:
        logger.exception("Error en /chat")
        raise HTTPException(status_code=500, detail=str(e))
