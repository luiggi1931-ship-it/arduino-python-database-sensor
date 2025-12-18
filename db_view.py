import tkinter as tk
from tkinter import ttk
import sqlite3

DB_NAME = "test_db/sistema.db"

def mostrar_db():
    ventana = tk.Toplevel()
    ventana.title("Consulta de Base de Datos")
    ventana.geometry("750x500")
    ventana.configure(bg="#34495e")
    ventana.resizable(False, False)

    tipo_var = tk.StringVar(value="agua")
    fecha_var = tk.StringVar(value="") 


    def actualizar_tabla():
        for fila in tabla.get_children():
            tabla.delete(fila)

        tipo = tipo_var.get()
        fecha = fecha_var.get().strip()

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        query = "SELECT * FROM lecturas WHERE tipo=?"
        params = [tipo]

        if fecha:
            query += " AND date(fecha_hora)=?"
            params.append(fecha)

        cursor.execute(query, params)
        resultados = cursor.fetchall()
        conn.close()

        for r in resultados:
            tabla.insert("", "end", values=r)

    filtro_frame = tk.Frame(ventana, bg="#2c3e50")
    filtro_frame.pack(fill="x", pady=10, padx=10)

    tk.Label(filtro_frame, text="Tipo:", bg="#2c3e50", fg="white").pack(side="left", padx=5)
    ttk.Combobox(filtro_frame, textvariable=tipo_var, values=["agua", "grano"], width=10).pack(side="left", padx=5)

    tk.Label(filtro_frame, text="Fecha (YYYY-MM-DD):", bg="#2c3e50", fg="white").pack(side="left", padx=5)
    tk.Entry(filtro_frame, textvariable=fecha_var, width=12).pack(side="left", padx=5)

    tk.Button(filtro_frame, text="Actualizar", bg="#27ae60", fg="white", command=actualizar_tabla).pack(side="left", padx=10)


    columnas = ("ID", "Tipo", "Porcentaje", "Fecha_Hora")
    tabla = ttk.Treeview(ventana, columns=columnas, show="headings", height=20)
    for col in columnas:
        tabla.heading(col, text=col)
        tabla.column(col, width=150 if col != "Porcentaje" else 100, anchor="center")
    tabla.pack(pady=10, padx=10, fill="both", expand=True)

    actualizar_tabla()  


def abrir_ventana():
    mostrar_db()
