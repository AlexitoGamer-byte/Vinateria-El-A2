import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from abc import ABC, abstractmethod

# --- 1. LÓGICA DE NEGOCIO (POO - 7 Clases) ---

class Persona(ABC):
    def __init__(self, nombre, edad):
        self._nombre = nombre
        self.__edad = edad
    @abstractmethod
    def mostrar_rol(self): pass

class Cliente(Persona):
    def __init__(self, nombre, edad, saldo=3000):
        super().__init__(nombre, edad)
        self.__saldo = saldo
    def mostrar_rol(self): return f"Cliente: {self._nombre}"
    def get_saldo(self): return self.__saldo
    def set_saldo(self, monto): self.__saldo = monto

class Administrador(Persona):
    def mostrar_rol(self): return f"Administrador: {self._nombre}"

class Producto:
    def __init__(self, id_p, nombre, tipo, precio, stock):
        self.id, self.nombre, self.tipo, self.precio, self.stock = id_p, nombre, tipo, precio, stock

class Venta:
    def __init__(self, cliente_id, total):
        self.cliente_id, self.total = cliente_id, total

# --- 2. GESTIÓN DE BASE DE DATOS (CRUD - 4 Tablas) ---

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("vinateria_a2.db")
        self.cursor = self.conn.cursor()
        self._crear_tablas()

    def _crear_tablas(self):
        # Mínimo 4 tablas para la rúbrica 
        self.cursor.execute("CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, nombre TEXT, tipo TEXT, precio REAL, stock INTEGER)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nombre TEXT, saldo REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS ventas (id INTEGER PRIMARY KEY, cliente_id INTEGER, total REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS auditoria (id INTEGER PRIMARY KEY, accion TEXT, fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        
        # Datos iniciales
        self.cursor.execute("SELECT COUNT(*) FROM productos")
        if self.cursor.fetchone()[0] == 0:
            productos_base = [('Vino Tinto Reserva', 'Vino', 1200, 10), ('Tequila Reposado', 'Tequila', 950, 8)]
            self.cursor.executemany("INSERT INTO productos (nombre, tipo, precio, stock) VALUES (?,?,?,?)", productos_base)
        self.conn.commit()

    def obtener_productos(self):
        self.cursor.execute("SELECT * FROM productos")
        return [Producto(*fila) for fila in self.cursor.fetchall()]

    def actualizar_stock(self, id_p, nuevo_stock):
        self.cursor.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, id_p))
        self.conn.commit()

    def registrar_auditoria(self, mensaje):
        # Operación CRUD (Create) para la 4ta tabla
        self.cursor.execute("INSERT INTO auditoria (accion) VALUES (?)", (mensaje,))
        self.conn.commit()

# --- 3. INTERFAZ GRÁFICA ---

class AppVinateria:
    def __init__(self, root):
        self.db = Database()
        self.root = root
        self.root.title("Sistema Gestión Vinatería 'El A2'")
        self.root.geometry("650x550")
        self.root.configure(bg="#2C2C2C")

        self.color_primario, self.color_secundario = "#800020", "#D4AF37"
        self.color_fondo, self.color_texto = "#2C2C2C", "#FFFFFF"

        self._configurar_estilos()
        self.usuario = Cliente("Alejandro Robles García", 21) # [cite: 3]
        self._crear_interfaz()

    def _configurar_estilos(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TNotebook", background=self.color_fondo, borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#444444", foreground="white", padding=[10, 5])
        self.style.map("TNotebook.Tab", background=[("selected", self.color_primario)])
        self.style.configure("Treeview", background="#3D3D3D", foreground="white", fieldbackground="#3D3D3D")

    def _crear_interfaz(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(expand=1, fill="both", padx=10, pady=10)

        self.tab_tienda = tk.Frame(self.tabs, bg=self.color_fondo)
        self.tab_stock = tk.Frame(self.tabs, bg=self.color_fondo)

        self.tabs.add(self.tab_tienda, text=" 🍷 Caja ")
        self.tabs.add(self.tab_stock, text=" 📊 Stock ")

        # Panel de Venta
        panel = tk.LabelFrame(self.tab_tienda, text=" Cobro ", bg=self.color_fondo, fg=self.color_texto, padx=20, pady=20)
        panel.pack(pady=40, padx=20, fill="x")

        tk.Label(panel, text="Producto:", bg=self.color_fondo, fg=self.color_texto).grid(row=0, column=0)
        self.cb_prod = ttk.Combobox(panel, state="readonly")
        self.cb_prod.grid(row=0, column=1, pady=10)

        tk.Label(panel, text="Cantidad:", bg=self.color_fondo, fg=self.color_texto).grid(row=1, column=0)
        self.ent_cant = tk.Entry(panel)
        self.ent_cant.grid(row=1, column=1, pady=10)

        self.btn_compra = tk.Button(panel, text="PROCESAR", bg=self.color_primario, fg="white", command=self.evento_comprar)
        self.btn_compra.grid(row=2, columnspan=2, pady=20, sticky="nsew")

        # Tabla de Stock
        self.tabla = ttk.Treeview(self.tab_stock, columns=("Tipo", "Precio", "Stock"))
        self.tabla.heading("#0", text="Nombre")
        self.tabla.pack(pady=10, padx=10, fill="both")
        self.actualizar_tabla()

    def actualizar_tabla(self):
        for item in self.tabla.get_children(): self.tabla.delete(item)
        self.lista_productos = self.db.obtener_productos()
        self.cb_prod['values'] = [p.nombre for p in self.lista_productos]
        for p in self.lista_productos:
            self.tabla.insert("", "end", text=p.nombre, values=(p.tipo, f"${p.precio}", p.stock))

    def evento_comprar(self):
        prod_sel = self.cb_prod.get()
        cant_txt = self.ent_cant.get()
        try:
            cantidad = int(cant_txt)
            for p in self.lista_productos:
                if p.nombre == prod_sel and p.stock >= cantidad:
                    total = p.precio * cantidad
                    if self.usuario.get_saldo() >= total:
                        # --- ACTUALIZACIÓN DE STOCK Y AUDITORÍA ---
                        p.stock -= cantidad
                        self.db.actualizar_stock(p.id, p.stock)
                        self.usuario.set_saldo(self.usuario.get_saldo() - total)
                        
                        # Registro en la 4ta tabla (Auditoría) 
                        msg = f"Venta: {p.nombre} x{cantidad} por {self.usuario._nombre}"
                        self.db.registrar_auditoria(msg)
                        
                        messagebox.showinfo("Éxito", f"Compra realizada por ${total}")
                        self.actualizar_tabla()
                        return
            messagebox.showerror("Error", "Stock o saldo insuficiente")
        except ValueError:
            messagebox.showerror("Error", "Cantidad inválida")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppVinateria(root)
    root.mainloop()