# API de Analítica (FastAPI)

API para analítica rápida de datasets CSV:
- Métricas básicas (nulos, duplicados, filas/columnas)
- Resumen numérico
- Consultas SQL con DuckDB
- Documentación automática Swagger / OpenAPI

## Cómo ejecutar
```bash
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
