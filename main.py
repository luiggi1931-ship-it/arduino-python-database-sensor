import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import database  # módulo de base de datos
import db_view  # ventana de base de datos

# ---------------- Intentar conexión Serial ----------------
try:
    import serial
    try:
        arduino = serial.Serial('COM3', 9600, timeout=1)
        time.sleep(2)
        SERIAL_OK = True
    except serial.SerialException:
        print("⚠️ No se pudo abrir el puerto COM3. Se usarán datos simulados.")
        arduino = None
        SERIAL_OK = False
except ImportError:
    print("⚠️ PySerial no está instalado. Se usarán datos simulados.")
    arduino = None
    SERIAL_OK = False

# ---------------- Inicializar base de datos ----------------
database.init_db()

# ---------------- Variables globales ----------------
agua_pct = 0
comida_pct = 0
agua_encendida = False
grano_encendido = False

# ---------------- Funciones ----------------
def enviar_comando(comando):
    global agua_encendida, grano_encendido
    if SERIAL_OK and arduino and arduino.is_open:
        arduino.write((comando + "\n").encode())

    if comando == "A_ON":
        agua_encendida = True
        database.guardar_accion("agua", "ON")
    elif comando == "A_OFF":
        agua_encendida = False
        database.guardar_accion("agua", "OFF")
    elif comando == "B_ON":
        grano_encendido = True
        database.guardar_accion("grano", "ON")
    elif comando == "B_OFF":
        grano_encendido = False
        database.guardar_accion("grano", "OFF")

    actualizar_estado()

def leer_datos():
    global agua_pct, comida_pct
    while True:
        if SERIAL_OK and arduino and arduino.is_open:
            try:
                linea = arduino.readline().decode().strip()
                if linea.startswith("A:"):
                    valor = float(linea[2:])
                    valor = max(0, min(100, valor))
                    agua_pct = valor
                    root.after(0, lambda: actualizar_agua(agua_pct))
                    database.guardar_lectura("agua", agua_pct)
                elif linea.startswith("G:"):
                    valor = float(linea[2:])
                    valor = max(0, min(100, valor))
                    comida_pct = valor
                    root.after(0, lambda: actualizar_comida(comida_pct))
                    database.guardar_lectura("grano", comida_pct)
            except:
                pass
        else:
            agua_pct = random.randint(0, 100)
            comida_pct = random.randint(0, 100)
            root.after(0, lambda: actualizar_agua(agua_pct))
            root.after(0, lambda: actualizar_comida(comida_pct))
            database.guardar_lectura("agua", agua_pct)
            database.guardar_lectura("grano", comida_pct)
        time.sleep(1)

def actualizar_agua(porcentaje):
    nivel_agua_var.set(f"{porcentaje:.0f} %")
    barra_agua['value'] = porcentaje

def actualizar_comida(porcentaje):
    nivel_grano_var.set(f"{porcentaje:.0f} %")
    barra_grano['value'] = porcentaje

def actualizar_estado():
    color_agua = "#e74c3c" if agua_encendida else "#2ecc71"
    color_grano = "#2ecc71" if grano_encendido else "#e74c3c"
    led_agua.config(bg=color_agua)
    led_grano.config(bg=color_grano)

def on_closing():
    try:
        if SERIAL_OK and arduino and arduino.is_open:
            arduino.close()
    except:
        pass
    root.destroy()

# ---------------- Interfaz ----------------
root = tk.Tk()
root.title("Control Agua y Grano (Simulación si Arduino no conectado)")
root.geometry("700x460")
root.configure(bg="#34495e")
root.resizable(False, False)
root.protocol("WM_DELETE_WINDOW", on_closing)

nivel_agua_var = tk.StringVar(value="0 %")
nivel_grano_var = tk.StringVar(value="0 %")

# --- Frame Agua ---
frame_agua = tk.Frame(root, bg="#2980b9", width=340, height=400, bd=5, relief="ridge")
frame_agua.pack(side="left", padx=10, pady=10)

tk.Label(frame_agua, text="💧 AGUA", font=("Helvetica", 26, "bold"), bg="#2980b9", fg="white").pack(pady=25)
tk.Label(frame_agua, textvariable=nivel_agua_var, font=("Helvetica", 20), bg="#2980b9", fg="white").pack(pady=10)
barra_agua = ttk.Progressbar(frame_agua, orient="horizontal", length=280, mode="determinate", maximum=100)
barra_agua.pack(pady=10)
led_agua = tk.Label(frame_agua, width=3, height=1, bg="#2980b9", bd=2, relief="sunken")
led_agua.pack(pady=5)
tk.Label(frame_agua, text="Estado Agua", bg="#2980b9", fg="white").pack()

btn_agua_on = tk.Button(frame_agua, text="Apagar Agua", font=("Helvetica", 14, "bold"),
                       bg="#c0392b", fg="white", activebackground="#2ecc71",
                       command=lambda: enviar_comando("A_ON"))
btn_agua_on.pack(pady=15, ipadx=20, ipady=8)

btn_agua_off = tk.Button(frame_agua, text="Encender Agua", font=("Helvetica", 14, "bold"),
                        bg="#27ae60", fg="white", activebackground="#e74c3c",
                        command=lambda: enviar_comando("A_OFF"))
btn_agua_off.pack(pady=5, ipadx=20, ipady=8)

# --- Frame Grano ---
frame_grano = tk.Frame(root, bg="#f39c12", width=340, height=400, bd=5, relief="ridge")
frame_grano.pack(side="right", padx=10, pady=10)

tk.Label(frame_grano, text="🌾 GRANO", font=("Helvetica", 26, "bold"), bg="#f39c12", fg="#222222").pack(pady=25)
tk.Label(frame_grano, textvariable=nivel_grano_var, font=("Helvetica", 20), bg="#f39c12", fg="#222222").pack(pady=10)
barra_grano = ttk.Progressbar(frame_grano, orient="horizontal", length=280, mode="determinate", maximum=100)
barra_grano.pack(pady=10)
led_grano = tk.Label(frame_grano, width=3, height=1, bg="#e74c3c", bd=2, relief="sunken")
led_grano.pack(pady=5)
tk.Label(frame_grano, text="Estado Grano", bg="#f39c12", fg="#222222").pack()

btn_grano_on = tk.Button(frame_grano, text="Encender Grano", font=("Helvetica", 14, "bold"),
                        bg="#27ae60", fg="white", activebackground="#2ecc71",
                        command=lambda: enviar_comando("B_ON"))
btn_grano_on.pack(pady=15, ipadx=20, ipady=8)

btn_grano_off = tk.Button(frame_grano, text="Apagar Grano", font=("Helvetica", 14, "bold"),
                         bg="#c0392b", fg="white", activebackground="#e74c3c",
                         command=lambda: enviar_comando("B_OFF"))
btn_grano_off.pack(pady=5, ipadx=20, ipady=8)

# ---------------- Botón para abrir Base de Datos ----------------
# Puedes usar un emoji como ícono simple: 💾
tk.Button(root, text="💾", bg="#8e44ad", fg="white", font=("Helvetica", 14, "bold"),
          command=db_view.abrir_ventana).pack(pady=5)

# Inicializar estado LED
actualizar_estado()

# Hilo de lectura (Arduino o simulación)
hilo = threading.Thread(target=leer_datos, daemon=True)
hilo.start()

root.mainloop()

