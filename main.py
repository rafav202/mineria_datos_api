from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from database.mysql_conexion import MySQLConexion
from prediction.modelo_prediccion import ModeloPrediccionMineria
from tunnel.cloudflare_tunnel import CloudflareTunnelManager

db_conexion = MySQLConexion(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="root",
    database="mineria_datos_db",
)
modelo_mineria = ModeloPrediccionMineria()
tunel_cloudflare = CloudflareTunnelManager(puerto_local=8000)


@asynccontextmanager
async def lifespan(app: FastAPI):
    tunel_cloudflare.iniciar_tunel()
    yield
    tunel_cloudflare.detener_tunel()


app = FastAPI(
    title="API Minería de Datos - Predicción",
    description="Conecta MySQL Workbench, entrena regresión lineal y expone datos GET para gráficas.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/")
def estado_servicio():
    return {
        "estado": "activo",
        "tunel_url": tunel_cloudflare.url_publica or "Iniciando...",
        "endpoint_graficas": "/api/graficas/prediccion",
    }


@app.get("/api/graficas/prediccion")
def obtener_graficas_prediccion(
    meses: int = Query(default=6, ge=1, le=24, description="Meses futuros a predecir")
):
    """Petición GET que consulta MySQL Workbench, predice y retorna los datos para las gráficas."""
    try:
        df = db_conexion.obtener_datos_historicos()
        prediccion = modelo_mineria.entrenar_y_predecir(df, meses_futuros=meses)
        return {
            "status": "ok",
            "fuente": "MySQL Workbench (mineria_datos_db)",
            "tunel_url": tunel_cloudflare.url_publica,
            **prediccion,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))