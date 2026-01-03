# Guía rápida: API de Analítica

Esta base de conocimiento se usa para RAG (búsqueda semántica).

## Endpoints principales (analytics_api)
- `/salud` (GET): estado del servicio
- `/metricas/basicas` (GET): métricas básicas del CSV (param `ruta_dataset`)
- `/metricas/resumen-numerico` (GET): describe de columnas numéricas (param `ruta_dataset`)
- `/consulta/sql` (POST): ejecutar SQL con DuckDB; tabla virtual `t`

## Ejemplo SQL
```sql
SELECT ciudad, SUM(monto) AS total
FROM t
GROUP BY ciudad
ORDER BY total DESC
LIMIT 5;
```
