import sqlite3
import os

DB_FOLDER = os.path.join(os.path.dirname(__file__), "test_db")
os.makedirs(DB_FOLDER, exist_ok=True)  
DB_NAME = os.path.join(DB_FOLDER, "sistema.db")


def init_db():
    """Crea las tablas si no existen"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lecturas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT,
        porcentaje INTEGER,
        fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS acciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dispositivo TEXT,
        accion TEXT,
        fecha_hora DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

def guardar_lectura(tipo, porcentaje):
    """Guarda una lectura (agua o grano)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO lecturas (tipo, porcentaje) VALUES (?, ?)", (tipo, porcentaje))
    conn.commit()
    conn.close()

def guardar_accion(dispositivo, accion):
    """Guarda una acción (ON/OFF)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO acciones (dispositivo, accion) VALUES (?, ?)", (dispositivo, accion))
    conn.commit()
    conn.close()
