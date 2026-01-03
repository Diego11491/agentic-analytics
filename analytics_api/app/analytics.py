import pandas as pd

def metricas_basicas(df: pd.DataFrame) -> dict:
    return {
        "filas": int(df.shape[0]),
        "columnas": int(df.shape[1]),
        "nombres_columnas": list(df.columns),
        "nulos_total": int(df.isna().sum().sum()),
        "nulos_por_columna": df.isna().sum().to_dict(),
        "duplicados": int(df.duplicated().sum()),
    }

def resumen_numerico(df: pd.DataFrame) -> dict:
    num = df.select_dtypes(include="number")
    if num.empty:
        return {"nota": "No hay columnas numéricas en el dataset."}

    desc = num.describe().T.reset_index(names=["columna"])
    return {"describe": desc.to_dict(orient="records")}
