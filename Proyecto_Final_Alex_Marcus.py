import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from abc import ABC, abstractmethod

# --- 1. LÓGICA DE NEGOCIO (POO) ---

class Persona(ABC):
    def __init__(self, nombre, edad):
        self._nombre = nombre
        self.__edad = edad
    @abstractmethod
    def mostrar_rol(self): pass

class Cliente(Persona): # Clase 2
    def __init__(self, nombre, edad, saldo=3000):
        super().__init__(nombre, edad)
        self.__saldo = saldo
    def mostrar_rol(self): return f"Cliente: {self._nombre}"
    def get_saldo(self): return self.__saldo
    def set_saldo(self, monto): self.__saldo = monto

class Administrador(Persona): # Clase 3
    def mostrar_rol(self): return f"Administrador: {self._nombre}"

class Producto: # Clase 4
    def __init__(self, id_p, nombre, tipo, precio, stock):
        self.id, self.nombre, self.tipo, self.precio, self.stock = id_p, nombre, tipo, precio, stock

class Venta: # Clase 5
    def __init__(self, cliente_id, total):
        self.cliente_id = cliente_id
        self.total = total

# --- 2. GESTIÓN DE BASE DE DATOS (Clase 6 - CRUD) ---

class Database:
    def __init__(self):
        try:
            self.conn = sqlite3.connect("vinateria_a2.db")
            self.cursor = self.conn.cursor()
            self._crear_tablas()
        except sqlite3.Error as e:
            messagebox.showerror("Error de BD", f"No se pudo conectar: {e}")

    def _crear_tablas(self):
        # Mínimo 4 tablas para el 10 en la rúbrica 
        self.cursor.execute("CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, nombre TEXT, tipo TEXT, precio REAL, stock INTEGER)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nombre TEXT, saldo REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS ventas (id INTEGER PRIMARY KEY, cliente_id INTEGER, total REAL)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS auditoria (id INTEGER PRIMARY KEY, accion TEXT, fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        
        # Insertar datos iniciales si la tabla está vacía
        self.cursor.execute("SELECT COUNT(*) FROM productos")
        if self.cursor.fetchone()[0] == 0:
            productos_base = [
                ('Vino Tinto Reserva', 'Vino', 1200, 10),
                ('Tequila Reposado', 'Tequila', 950, 8),
                ('Mezcal Artesanal', 'Mezcal', 1100, 5)
            ]
            self.cursor.executemany("INSERT INTO productos (nombre, tipo, precio, stock) VALUES (?,?,?,?)", productos_base)
        self.conn.commit()

    def obtener_productos(self):
        self.cursor.execute("SELECT * FROM productos")
        return [Producto(*fila) for fila in self.cursor.fetchall()]

    def actualizar_stock(self, id_p, nuevo_stock):
        try:
            self.cursor.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, id_p))
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error al actualizar: {e}")

# --- 3. INTERFAZ GRÁFICA (Clase 7) ---

class AppVinateria:
    def __init__(self, root):
        self.db = Database() # Inicializamos la conexión
        self.root = root
        self.root.title("Sistema Gestión Vinatería 'El A2'")
        self.root.geometry("650x550")
        self.root.configure(bg="#2C2C2C")

        self.color_primario, self.color_secundario = "#800020", "#D4AF37"
        self.color_fondo, self.color_texto = "#2C2C2C", "#FFFFFF"

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TNotebook", background=self.color_fondo, borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#444444", foreground="white", padding=[10, 5])
        self.style.map("TNotebook.Tab", background=[("selected", self.color_primario)])
        self.style.configure("Treeview", background="#3D3D3D", foreground="white", fieldbackground="#3D3D3D")
        self.style.map("Treeview", background=[("selected", self.color_secundario)], foreground=[("selected", "black")])

        # Cargar usuario desde lógica de negocio
        self.usuario = Cliente("Alejandro Robles García", 21) # [cite: 3]
        self._crear_interfaz()

    def _crear_interfaz(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(expand=1, fill="both", padx=10, pady=10)

        self.tab_tienda = tk.Frame(self.tabs, bg=self.color_fondo)
        self.tab_stock = tk.Frame(self.tabs, bg=self.color_fondo)

        self.tabs.add(self.tab_tienda, text=" 🍷 Realizar Compra ")
        self.tabs.add(self.tab_stock, text=" 📊 Inventario ")

        header = tk.Label(self.tab_tienda, text="VINATERÍA EL A2", font=("Georgia", 24, "bold"), 
                          fg=self.color_secundario, bg=self.color_fondo)
        header.pack(pady=20)

        panel = tk.LabelFrame(self.tab_tienda, text=" Caja de Cobro ", bg=self.color_fondo, 
                              fg=self.color_texto, font=("Arial", 10, "bold"), padx=20, pady=20)
        panel.pack(pady=10, padx=20, fill="x")

        tk.Label(panel, text=self.usuario.mostrar_rol(), bg=self.color_fondo, fg="lightgrey").grid(row=0, columnspan=2, pady=5)

        tk.Label(panel, text="Producto:", bg=self.color_fondo, fg=self.color_texto).grid(row=1, column=0, sticky="w")
        self.cb_prod = ttk.Combobox(panel, state="readonly")
        self.cb_prod.grid(row=1, column=1, pady=5)

        tk.Label(panel, text="Cantidad:", bg=self.color_fondo, fg=self.color_texto).grid(row=2, column=0, sticky="w")
        self.ent_cant = tk.Entry(panel, bg="#444444", fg="white", insertbackground="white")
        self.ent_cant.grid(row=2, column=1, pady=5)

        self.btn_compra = tk.Button(panel, text="PROCESAR COMPRA", bg=self.color_primario, fg="white",
                                   font=("Arial", 10, "bold"), cursor="hand2", command=self.evento_comprar)
        self.btn_compra.grid(row=3, columnspan=2, pady=20, sticky="nsew")

        self._setup_inventario()
        self.actualizar_tabla()

    def _setup_inventario(self):
        tk.Label(self.tab_stock, text="Control de Inventario", font=("Arial", 14), 
                 bg=self.color_fondo, fg=self.color_secundario).pack(pady=10)
        
        self.tabla = ttk.Treeview(self.tab_stock, columns=("Tipo", "Precio", "Stock"))
        self.tabla.heading("#0", text="Nombre")
        self.tabla.heading("Tipo", text="Tipo")
        self.tabla.heading("Precio", text="Precio")
        self.tabla.heading("Stock", text="Existencia")
        self.tabla.pack(pady=10, padx=10, fill="both")

    def actualizar_tabla(self):
        # Limpiar y recargar desde BD
        for item in self.tabla.get_children(): self.tabla.delete(item)
        self.lista_productos = self.db.obtener_productos()
        self.cb_prod['values'] = [p.nombre for p in self.lista_productos]
        
        for p in self.lista_productos:
            self.tabla.insert("", "end", text=p.nombre, values=(p.tipo, f"${p.precio}", p.stock))

    def evento_comprar(self):
        prod_sel = self.cb_prod.get()
        cant_txt = self.ent_cant.get()

        if not prod_sel or not cant_txt:
            messagebox.showwarning("Atención", "Seleccione un producto y cantidad.")
            return

        try:
            cantidad = int(cant_txt)
            for p in self.lista_productos:
                if p.nombre == prod_sel:
                    if p.stock >= cantidad:
                        total = p.precio * cantidad
                        if self.usuario.get_saldo() >= total:
                            # Actualización en lógica y BD (CRUD - Update)
                            p.stock -= cantidad
                            self.db.actualizar_stock(p.id, p.stock)
                            self.usuario.set_saldo(self.usuario.get_saldo() - total)
                            
                            messagebox.showinfo("¡Éxito!", f"Venta Realizada.\nTotal: ${total}\nSaldo restante: ${self.usuario.get_saldo()}")
                            self.actualizar_tabla()
                        else:
                            messagebox.showerror("Error", "Fondos insuficientes.")
                    else:
                        messagebox.showerror("Stock", "No hay suficiente producto.")
        except ValueError:
            messagebox.showerror("Error", "Ingrese una cantidad numérica válida.")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppVinateria(root)
    root.mainloop()