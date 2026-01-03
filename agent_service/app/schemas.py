from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(..., description="Pregunta del usuario")
    ruta_dataset: str | None = Field(
        default=None,
        description="Ruta del CSV en el servicio de analítica. Ej: data/ventas_demo.csv",
    )
    mostrar_pasos: bool = Field(default=True, description="Devuelve trazas resumidas de tools")

class ChatResponse(BaseModel):
    answer: str
    pasos: list[dict] | None = None
