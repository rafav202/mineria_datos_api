import mysql.connector
from mysql.connector import Error
import pandas as pd


class MySQLConexion:
    """Clase encargada de conectar Python con MySQL Workbench y extraer los datos históricos."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 3306,
        user: str = "root",
        password: str = "root",
        database: str = "mineria_datos_db",
    ):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database

    def crear_conexion(self):
        """Abre y retorna una conexión activa hacia el servidor local MySQL."""
        try:
            conexion = mysql.connector.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
            )
            if conexion.is_connected():
                return conexion
        except Error as e:
            raise ConnectionError(f"Error al conectar con MySQL Workbench: {e}")

    def obtener_datos_historicos(self) -> pd.DataFrame:
        """Consulta la tabla historial_demanda_medicamentos y devuelve un DataFrame de pandas."""
        conexion = self.crear_conexion()
        try:
            consulta = """
                SELECT
                    id,
                    mes_numero,
                    etiqueta_mes,
                    medicamento,
                    categoria,
                    consultas_registradas,
                    unidades_dispensadas,
                    temperatura_promedio
                FROM historial_demanda_medicamentos
                ORDER BY mes_numero ASC;
            """
            return pd.read_sql(consulta, conexion)
        finally:
            if conexion and conexion.is_connected():
                conexion.close()