from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import logging
import pandas as pd
import duckdb

from .logging_config import configurar_logging
from .schemas import ConsultaSQLRequest, ConsultaSQLResponse
from .analytics import metricas_basicas, resumen_numerico

configurar_logging()
logger = logging.getLogger("api-analitica")

app = FastAPI(
    title="API de Analítica (FastAPI)",
    version="1.0.0",
    description=(
        "API para analítica básica sobre datasets CSV: métricas, resumen numérico y consultas SQL "
        "con DuckDB. Incluye logging y documentación automática (Swagger/OpenAPI)."
    ),
    contact={
        "name": "Diego Ventura",
        "url": "https://github.com/Diego11491"  
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Sistema"], summary="Inicio")
def inicio():
    return {
        "mensaje": "API de Analítica activa ✅",
        "docs": "/docs",
        "salud": "/salud"
    }

@app.get("/salud", tags=["Sistema"], summary="Estado del servicio")
def salud():
    return {"estado": "ok"}

@app.get(
    "/metricas/basicas",
    tags=["Métricas"],
    summary="Métricas básicas del dataset",
    description="Devuelve filas, columnas, nulos y duplicados del CSV."
)
def metricas_basicas_endpoint(ruta_dataset: str):
    try:
        df = pd.read_csv(ruta_dataset)
        logger.info("Métricas básicas calculadas | dataset=%s | filas=%s", ruta_dataset, df.shape[0])
        return metricas_basicas(df)
    except Exception as e:
        logger.exception("Error leyendo dataset para métricas básicas")
        raise HTTPException(status_code=400, detail=str(e))

@app.get(
    "/metricas/resumen-numerico",
    tags=["Métricas"],
    summary="Resumen numérico",
    description="Describe columnas numéricas (count, mean, std, min, percentiles, max)."
)
def resumen_numerico_endpoint(ruta_dataset: str):
    try:
        df = pd.read_csv(ruta_dataset)
        logger.info("Resumen numérico generado | dataset=%s", ruta_dataset)
        return resumen_numerico(df)
    except Exception as e:
        logger.exception("Error leyendo dataset para resumen numérico")
        raise HTTPException(status_code=400, detail=str(e))

@app.post(
    "/consulta/sql",
    response_model=ConsultaSQLResponse,
    tags=["Consultas"],
    summary="Ejecutar SQL sobre el CSV",
    description=(
        "Ejecuta una consulta SQL (DuckDB) sobre el archivo CSV. "
        "La tabla se llama 't'. Ej: SELECT ciudad, SUM(monto) total FROM t GROUP BY ciudad;"
    )
)
def consulta_sql(req: ConsultaSQLRequest):
    try:
        con = duckdb.connect(database=":memory:")

        # Vista 't' leyendo el CSV
        con.execute(f"CREATE VIEW t AS SELECT * FROM read_csv_auto('{req.ruta_dataset}')")

        df = con.execute(req.sql).df()
        data = df.to_dict(orient="records")

        logger.info("Consulta SQL OK | dataset=%s | filas=%s", req.ruta_dataset, len(data))
        return ConsultaSQLResponse(filas=len(data), data=data)

    except Exception as e:
        logger.exception("Error ejecutando SQL")
        raise HTTPException(status_code=400, detail=str(e))
