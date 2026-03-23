"""
Módulo para manejar la conexión a la base de datos SQLite
"""

import sqlite3
import os

# Obtener la ruta correcta sin importar desde dónde se ejecute
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'database', 'cimunr.db')

class Database:
    """Clase para manejar la conexión a la base de datos"""
    
    @staticmethod
    def get_connection():
        """Obtiene una conexión a la base de datos"""
        try:
            # Crear directorio si no existe
            os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row  # Permite acceder por nombre de columna
            return conn
        except sqlite3.Error as e:
            print(f"Error al conectar a la base de datos: {e}")
            return None
    
    @staticmethod
    def execute_query(query, params=None):
        """Ejecuta una consulta SQL"""
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                conn.commit()
                return cursor
            except sqlite3.Error as e:
                print(f"Error al ejecutar consulta: {e}")
                return None
            finally:
                conn.close()
        return None
    
    @staticmethod
    def fetch_all(query, params=None):
        """Ejecuta una consulta y devuelve todos los resultados"""
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                return cursor.fetchall()
            except sqlite3.Error as e:
                print(f"Error al obtener datos: {e}")
                return []
            finally:
                conn.close()
        return []
    
    @staticmethod
    def fetch_one(query, params=None):
        """Ejecuta una consulta y devuelve un solo resultado"""
        conn = Database.get_connection()
        if conn:
            cursor = conn.cursor()
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                return cursor.fetchone()
            except sqlite3.Error as e:
                print(f"Error al obtener dato: {e}")
                return None
            finally:
                conn.close()
        return None