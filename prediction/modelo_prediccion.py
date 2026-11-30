import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score


class ModeloPrediccionMineria:
    """Clase que entrena un modelo de regresión lineal con los datos de MySQL y proyecta valores futuros."""

    def __init__(self):
        self.modelo_unidades = LinearRegression()
        self.modelo_consultas = LinearRegression()

    def entrenar_y_predecir(self, df: pd.DataFrame, meses_futuros: int = 6) -> dict:
        if df.empty or len(df) < 3:
            raise ValueError("No hay suficientes registros en MySQL para entrenar el modelo.")

        X = df[["mes_numero", "temperatura_promedio"]].values
        y_unidades = df["unidades_dispensadas"].values
        y_consultas = df["consultas_registradas"].values

        self.modelo_unidades.fit(X, y_unidades)
        self.modelo_consultas.fit(X, y_consultas)

        pred_historica = self.modelo_unidades.predict(X)
        r2 = float(r2_score(y_unidades, pred_historica))
        mae = float(mean_absolute_error(y_unidades, pred_historica))

        serie_historica = [
            {
                "mes_numero": int(fila["mes_numero"]),
                "etiqueta": str(fila["etiqueta_mes"]),
                "medicamento": str(fila["medicamento"]),
                "unidades_reales": int(fila["unidades_dispensadas"]),
                "consultas_reales": int(fila["consultas_registradas"]),
                "tipo": "historico",
            }
            for _, fila in df.iterrows()
        ]

        ultimo_mes = int(df["mes_numero"].max())
        temp_media = float(df["temperatura_promedio"].mean())
        nombres_meses = [
            "Ene", "Feb", "Mar", "Abr", "May", "Jun",
            "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
        ]

        serie_prediccion = []
        for i in range(1, meses_futuros + 1):
            mes_proyectado = ultimo_mes + i
            anio = 2025 + ((mes_proyectado - 1) // 12)
            etiqueta = f"{nombres_meses[(mes_proyectado - 1) % 12]} {anio}"

            entrada_futura = np.array([[mes_proyectado, temp_media]])
            unidades_pred = max(
                0, round(float(self.modelo_unidades.predict(entrada_futura)[0]), 1)
            )
            consultas_pred = max(
                0, round(float(self.modelo_consultas.predict(entrada_futura)[0]), 1)
            )

            serie_prediccion.append({
                "mes_numero": mes_proyectado,
                "etiqueta": etiqueta,
                "medicamento": str(df["medicamento"].iloc[0]),
                "unidades_predichas": unidades_pred,
                "consultas_predichas": consultas_pred,
                "tipo": "prediccion",
            })

        return {
            "algoritmo": "Regresión Lineal Múltiple (scikit-learn)",
            "metricas": {
                "r2_precision": round(r2, 4),
                "error_medio_absoluto_mae": round(mae, 2),
                "registros_entrenamiento": len(df),
            },
            "datos_grafica": {
                "historicos": serie_historica,
                "predicciones": serie_prediccion,
            },
        }