import httpx
from pydantic import BaseModel, Field
from langchain_core.tools import StructuredTool
from .config import ANALYTICS_API_URL
import json
from typing import Any


class RutaDatasetArgs(BaseModel):
    ruta_dataset: str = Field(..., description="Ruta del CSV, ej: data/ventas_demo.csv")


class ConsultaSQLArgs(BaseModel):
    ruta_dataset: str = Field(..., description="Ruta del CSV, ej: data/ventas_demo.csv")
    sql: str = Field(..., description="Consulta SQL usando la tabla virtual 't'")


async def _get(path: str, params: dict | None = None) -> dict:
    url = f"{ANALYTICS_API_URL}{path}"
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        return r.json()


async def _post(path: str, json: dict) -> dict:
    url = f"{ANALYTICS_API_URL}{path}"
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, json=json)
        r.raise_for_status()
        return r.json()


# --- funciones "core" (las que llaman a la API) ---


async def salud_api() -> dict:
    return await _get("/salud")


async def metricas_basicas(ruta_dataset: str) -> dict:
    ruta_dataset = _coerce_ruta_dataset(ruta_dataset)
    return await _get("/metricas/basicas", params={"ruta_dataset": ruta_dataset})


async def resumen_numerico(ruta_dataset: str) -> dict:
    ruta_dataset = _coerce_ruta_dataset(ruta_dataset)
    return await _get(
        "/metricas/resumen-numerico", params={"ruta_dataset": ruta_dataset}
    )


async def consulta_sql(ruta_dataset: str, sql: str) -> dict:
    ruta_dataset = _coerce_ruta_dataset(ruta_dataset)
    return await _post("/consulta/sql", {"ruta_dataset": ruta_dataset, "sql": sql})


def build_analytics_tools():
    return [
        StructuredTool.from_function(
            name="salud_api",
            description="Verifica si la API de Analítica (FastAPI) está activa.",
            coroutine=salud_api,
        ),
        StructuredTool.from_function(
            name="metricas_basicas",
            description="Métricas básicas del dataset (filas, columnas, nulos, duplicados).",
            args_schema=RutaDatasetArgs,
            coroutine=metricas_basicas,
        ),
        StructuredTool.from_function(
            name="resumen_numerico",
            description="Resumen estadístico de columnas numéricas del dataset.",
            args_schema=RutaDatasetArgs,
            coroutine=resumen_numerico,
        ),
        StructuredTool.from_function(
            name="consulta_sql",
            description="Ejecuta SQL (DuckDB) sobre el dataset. Tabla: 't'.",
            args_schema=ConsultaSQLArgs,
            coroutine=consulta_sql,
        ),
    ]


def _coerce_ruta_dataset(value: Any) -> str:
    """
    Acepta:
    - "data/ventas_demo.csv"
    - {"ruta_dataset": "data/ventas_demo.csv"}
    - '{"ruta_dataset": "data/ventas_demo.csv"}'
    y devuelve siempre el string ruta.
    """
    if isinstance(value, dict):
        return str(value.get("ruta_dataset", "")).strip()

    if isinstance(value, str):
        s = value.strip()
        if s.startswith("{") and "ruta_dataset" in s:
            try:
                obj = json.loads(s)
                if isinstance(obj, dict) and "ruta_dataset" in obj:
                    return str(obj["ruta_dataset"]).strip()
            except Exception:
                pass
        return s

    return str(value).strip()
