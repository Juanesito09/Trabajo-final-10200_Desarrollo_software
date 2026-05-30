import sqlite3
import os
import tkinter as tk
from tkinter import ttk, messagebox

# --- CONFIGURACIÓN DE LA BASE DE DATOS ---
DB_NAME = "pqr.db"

def inicializar_bd():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS pqrs(
            no_radicado INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_cliente TEXT,
            n_identificacion INTEGER,
            correo_cliente TEXT,
            numero_contacto INTEGER,
            asunto TEXT,
            descripcion TEXT,
            estado TEXT,
            fecha_radicado TEXT,
            fecha_cierre TEXT,
            procede_o_no TEXT
        )
    """)
    conn.commit()
    conn.close()

# --- FUNCIONES LÓGICAS DE LA APLICACIÓN ---

def registrar_pqr_gui():
    # Obtener datos de los campos de texto
    datos = (
        entry_nombre.get(), entry_id.get(), entry_correo.get(),
        entry_contacto.get(), entry_asunto.get(), txt_descripcion.get("1.0", tk.END).strip(),
        combo_estado.get(), entry_fecha_rad.get(), entry_fecha_cie.get(), combo_procede.get()
    )
    
    # Validación básica (Campos obligatorios)
    if not datos[0] or not datos[1] or not datos[4]:
        messagebox.showwarning("Campos vacíos", "Por favor llena los campos obligatorios: Nombre, ID y Asunto.")
        return

    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("""
            INSERT INTO pqrs (nombre_cliente, n_identificacion, correo_cliente, numero_contacto, 
            asunto, descripcion, estado, fecha_radicado, fecha_cierre, procede_o_no) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, datos)
        conn.commit()
        conn.close()
        
        messagebox.showinfo("Éxito", "PQR radicada exitosamente.")
        limpiar_formulario_registro()
        actualizar_tabla_pqrs()
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar en la base de datos: {e}")

def actualizar_tabla_pqrs():
    # Limpiar filas actuales de la tabla
    for fila in tabla.get_children():
        tabla.delete(fila)
        
    # Consultar datos frescos
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM pqrs")
    filas = c.fetchall()
    conn.close()
    
    # Insertar en la tabla visual
    for fila in filas:
        tabla.insert("", tk.END, values=fila)

def cargar_pqr_seleccionada(event):
    # Detecta qué registro de la tabla fue clickeado y llena el formulario de edición
    seleccion = tabla.focus()
    if not seleccion:
        return
        
    valores = tabla.item(seleccion, 'values')
    
    # Llenar los campos de la zona de edición/actualización
    lbl_id_radicado.config(text=valores[0])
    edit_nombre.delete(0, tk.END); edit_nombre.insert(0, valores[1])
    edit_id.delete(0, tk.END); edit_id.insert(0, valores[2])
    edit_correo.delete(0, tk.END); edit_correo.insert(0, valores[3])
    edit_contacto.delete(0, tk.END); edit_contacto.insert(0, valores[4])
    edit_asunto.delete(0, tk.END); edit_asunto.insert(0, valores[5])
    
    txt_edit_descripcion.delete("1.0", tk.END)
    txt_edit_descripcion.insert("1.0", valores[6])
    
    combo_edit_estado.set(valores[7])
    edit_fecha_rad.delete(0, tk.END); edit_fecha_rad.insert(0, valores[8])
    edit_fecha_cie.delete(0, tk.END); edit_fecha_cie.insert(0, valores[9])
    combo_edit_procede.set(valores[10])

def modificar_pqr_gui():
    radicado = lbl_id_radicado.cget("text")
    if radicado == "--":
        messagebox.showwarning("Selección requerida", "Por favor, selecciona primero una PQR de la tabla.")
        return
        
    datos = (
        edit_nombre.get(), edit_id.get(), edit_correo.get(), edit_contacto.get(),
        edit_asunto.get(), txt_edit_descripcion.get("1.0", tk.END).strip(),
        combo_edit_estado.get(), edit_fecha_rad.get(), edit_fecha_cie.get(),
        combo_edit_procede.get(), radicado
    )
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        UPDATE pqrs SET nombre_cliente=?, n_identificacion=?, correo_cliente=?, numero_contacto=?, 
        asunto=?, descripcion=?, estado=?, fecha_radicado=?, fecha_cierre=?, procede_o_no=? 
        WHERE no_radicado=?
    """, datos)
    conn.commit()
    conn.close()
    
    messagebox.showinfo("Actualizado", f"PQR Radicado N° {radicado} actualizada correctamente.")
    limpiar_formulario_edicion()
    actualizar_tabla_pqrs()

def eliminar_pqr_gui():
    radicado = lbl_id_radicado.cget("text")
    if radicado == "--":
        messagebox.showwarning("Selección requerida", "Por favor, selecciona la PQR que deseas eliminar en la tabla.")
        return
        
    respuesta = messagebox.askyesno("Confirmar", f"¿Estás seguro de que deseas eliminar permanentemente el radicado N° {radicado}?")
    if respuesta:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM pqrs WHERE no_radicado=?", (radicado,))
        conn.commit()
        conn.close()
        
        messagebox.showinfo("Eliminado", "La PQR ha sido eliminada.")
        limpiar_formulario_edicion()
        actualizar_tabla_pqrs()

def limpiar_formulario_registro():
    entry_nombre.delete(0, tk.END); entry_id.delete(0, tk.END); entry_correo.delete(0, tk.END)
    entry_contacto.delete(0, tk.END); entry_asunto.delete(0, tk.END); txt_descripcion.delete("1.0", tk.END)
    combo_estado.set("Nuevo"); entry_fecha_rad.delete(0, tk.END); entry_fecha_cie.delete(0, tk.END)
    combo_procede.set("Pendiente")

def limpiar_formulario_edicion():
    lbl_id_radicado.config(text="--")
    edit_nombre.delete(0, tk.END); edit_id.delete(0, tk.END); edit_correo.delete(0, tk.END)
    edit_contacto.delete(0, tk.END); edit_asunto.delete(0, tk.END); txt_edit_descripcion.delete("1.0", tk.END)
    combo_edit_estado.set(""); edit_fecha_rad.delete(0, tk.END); edit_fecha_cie.delete(0, tk.END)
    combo_edit_procede.set("")

# --- INTERFAZ GRÁFICA (GUI) ---

inicializar_bd()

root = tk.Tk()
root.title("Sistema de Gestión de PQRS - Base de Datos")
root.geometry("1100x650")

# Panel de Pestañas
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

pestana_registro = ttk.Frame(notebook)
pestana_gestion = ttk.Frame(notebook)

notebook.add(pestana_registro, text="Registrar PQR")
notebook.add(pestana_gestion, text="Gestionar / Listar PQRS")

# ==================== PESTAÑA 1: REGISTRO ====================
frame_form = tk.LabelFrame(pestana_registro, text=" Formulario de Radicación ", font=("Arial", 11, "bold"), padx=15, pady=15)
frame_form.pack(fill="both", expand=True, padx=20, pady=20)

# Organizado usando .grid() para filas y columnas limpias
labels = ["Nombre Cliente *:", "N° Identificación *:", "Correo Cliente:", "Número Contacto:", "Asunto *:", "Estado:", "Fecha Radicado:", "Fecha Cierre:", "Procede o No:"]
for i, texto in enumerate(labels):
    tk.Label(frame_form, text=texto, font=("Arial", 10)).grid(row=i if i<5 else i-5, column=0 if i<5 else i*2, sticky="e", pady=8, padx=5)

# Widgets de entrada (Registro)
entry_nombre = tk.Entry(frame_form, width=30); entry_nombre.grid(row=0, column=1, pady=8)
entry_id = tk.Entry(frame_form, width=30); entry_id.grid(row=1, column=1, pady=8)
entry_correo = tk.Entry(frame_form, width=30); entry_correo.grid(row=2, column=1, pady=8)
entry_contacto = tk.Entry(frame_form, width=30); entry_contacto.grid(row=3, column=1, pady=8)
entry_asunto = tk.Entry(frame_form, width=30); entry_asunto.grid(row=4, column=1, pady=8)

combo_estado = ttk.Combobox(frame_form, values=["Nuevo", "En Proceso", "Resuelto", "Cerrado"], width=27, state="readonly")
combo_estado.set("Nuevo"); combo_estado.grid(row=0, column=3, pady=8, padx=5)

entry_fecha_rad = tk.Entry(frame_form, width=30); entry_fecha_rad.grid(row=1, column=3, pady=8, padx=5)
entry_fecha_cie = tk.Entry(frame_form, width=30); entry_fecha_cie.grid(row=2, column=3, pady=8, padx=5)

combo_procede = ttk.Combobox(frame_form, values=["Si", "No", "Pendiente"], width=27, state="readonly")
combo_procede.set("Pendiente"); combo_procede.grid(row=3, column=3, pady=8, padx=5)

# Descripción (Ocupa una sección más grande abajo)
tk.Label(frame_form, text="Descripción del caso:").grid(row=5, column=0, sticky="ne", pady=10)
txt_descripcion = tk.Text(frame_form, width=70, height=6, font=("Arial", 10))
txt_descripcion.grid(row=5, column=1, columnspan=3, sticky="w", pady=10)

# Botón Guardar
btn_guardar = tk.Button(frame_form, text="Radicar PQR", bg="#28a745", fg="white", font=("Arial", 11, "bold"), width=20, command=registrar_pqr_gui)
btn_guardar.grid(row=6, column=1, columnspan=2, pady=20)


# ==================== PESTAÑA 2: GESTIÓN (TABLA, EDITAR, BORRAR) ====================
# Divisor Superior: La Tabla
frame_tabla = tk.Frame(pestana_gestion)
frame_tabla.pack(fill="both", expand=True, padx=10, pady=10)

columnas = ("Radicado", "Nombre", "ID Cliente", "Correo", "Contacto", "Asunto", "Descripción", "Estado", "F. Radicado", "F. Cierre", "Procede")
tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=8)

# Configurar cabeceras de columnas y anchos
anchos = [70, 120, 90, 110, 90, 100, 150, 80, 80, 80, 70]
for col, ancho in zip(columnas, anchos):
    tabla.heading(col, text=col)
    tabla.column(col, width=ancho, anchor="center" if col != "Descripción" and col != "Nombre" else "w")

# Scrollbar para la tabla
scroll = ttk.Scrollbar(frame_tabla, orient="vertical", command=tabla.yview)
tabla.configure(yscrollcommand=scroll.set)
tabla.pack(side="left", fill="both", expand=True)
scroll.pack(side="right", fill="y")

# Al hacer click en una fila de la tabla, se cargan los campos inferiores
tabla.bind("<<TreeviewSelect>>", cargar_pqr_seleccionada)

# Divisor Inferior: Formulario de Edición y acciones
frame_edicion = tk.LabelFrame(pestana_gestion, text=" Panel de Modificación y Estado ", font=("Arial", 10, "bold"), pady=5)
frame_edicion.pack(fill="x", padx=10, pady=5)

# Fila 0 de edición: ID de radicado seleccionado
tk.Label(frame_edicion, text="Radicado Seleccionado N°:", font=("Arial", 10, "bold"), fg="blue").grid(row=0, column=0, sticky="w", padx=10)
lbl_id_radicado = tk.Label(frame_edicion, text="--", font=("Arial", 12, "bold"), fg="red")
lbl_id_radicado.grid(row=0, column=1, sticky="w")

# Campos para editar (Reducidos para encajar abajo)
tk.Label(frame_edicion, text="Nombre:").grid(row=1, column=0, sticky="e", pady=2)
edit_nombre = tk.Entry(frame_edicion, width=22); edit_nombre.grid(row=1, column=1, pady=2)

tk.Label(frame_edicion, text="ID Cliente:").grid(row=2, column=0, sticky="e", pady=2)
edit_id = tk.Entry(frame_edicion, width=22); edit_id.grid(row=2, column=1, pady=2)

tk.Label(frame_edicion, text="Correo:").grid(row=1, column=2, sticky="e", pady=2)
edit_correo = tk.Entry(frame_edicion, width=22); edit_correo.grid(row=1, column=3, pady=2)

tk.Label(frame_edicion, text="Contacto:").grid(row=2, column=2, sticky="e", pady=2)
edit_contacto = tk.Entry(frame_edicion, width=22); edit_contacto.grid(row=2, column=3, pady=2)

tk.Label(frame_edicion, text="Asunto:").grid(row=1, column=4, sticky="e", pady=2)
edit_asunto = tk.Entry(frame_edicion, width=22); edit_asunto.grid(row=1, column=5, pady=2)

tk.Label(frame_edicion, text="Estado:").grid(row=2, column=4, sticky="e", pady=2)
combo_edit_estado = ttk.Combobox(frame_edicion, values=["Nuevo", "En Proceso", "Resuelto", "Cerrado"], width=19, state="readonly")
combo_edit_estado.grid(row=2, column=5, pady=2)

tk.Label(frame_edicion, text="F. Radicado:").grid(row=1, column=6, sticky="e", pady=2)
edit_fecha_rad = tk.Entry(frame_edicion, width=15); edit_fecha_rad.grid(row=1, column=7, pady=2, padx=5)

tk.Label(frame_edicion, text="F. Cierre:").grid(row=2, column=6, sticky="e", pady=2)
edit_fecha_cie = tk.Entry(frame_edicion, width=15); edit_fecha_cie.grid(row=2, column=7, pady=2, padx=5)

tk.Label(frame_edicion, text="Procede:").grid(row=1, column=8, sticky="e", pady=2)
combo_edit_procede = ttk.Combobox(frame_edicion, values=["Si", "No", "Pendiente"], width=12, state="readonly")
combo_edit_procede.grid(row=1, column=9, pady=2, padx=5)

# Cuadro de descripción para edición
tk.Label(frame_edicion, text="Descripción:").grid(row=3, column=0, sticky="ne", padx=5)
txt_edit_descripcion = tk.Text(frame_edicion, width=60, height=2, font=("Arial", 9))
txt_edit_descripcion.grid(row=3, column=1, columnspan=5, sticky="w", pady=5)

# Botones de Acción inferior
btn_actualizar = tk.Button(frame_edicion, text="Actualizar Cambios", bg="#007bff", fg="white", font=("Arial", 10, "bold"), width=18, command=modificar_pqr_gui)
btn_actualizar.grid(row=3, column=6, columnspan=2, pady=5)

btn_eliminar = tk.Button(frame_edicion, text="Eliminar Registro", bg="#dc3545", fg="white", font=("Arial", 10, "bold"), width=15, command=eliminar_pqr_gui)
btn_eliminar.grid(row=3, column=8, columnspan=2, pady=5)


# --- INICIO DE LA APLICACIÓN ---
actualizar_tabla_pqrs() # Cargar datos existentes al iniciar
root.mainloop()