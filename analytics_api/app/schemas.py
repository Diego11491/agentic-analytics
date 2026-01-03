from pydantic import BaseModel, Field

class ConsultaSQLRequest(BaseModel):
    ruta_dataset: str = Field(..., description="Ruta relativa del archivo CSV. Ej: data/ventas_demo.csv")
    sql: str = Field(..., description="Consulta SQL (DuckDB) usando la tabla virtual 't'")

class ConsultaSQLResponse(BaseModel):
    filas: int
    data: list[dict]
