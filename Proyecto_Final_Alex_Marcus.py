import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from abc import ABC, abstractmethod

# --- 1. LÓGICA DE NEGOCIO (POO - 7 Clases Implementadas)  ---
## Versión final del proyecto - Alejandro Robles & Marcos Moreno xd## 

class Persona(ABC):
    """Clase abstracta que define la estructura básica de una persona[cite: 36]."""
    def __init__(self, nombre, edad):
        self._nombre = nombre
        self.__edad = edad
    
    @abstractmethod
    def mostrar_rol(self):
        """Método abstracto para el polimorfismo del sistema[cite: 34]."""
        pass

class Cliente(Persona):
    """Representa a un cliente del sistema con saldo gestionable[cite: 43]."""
    def __init__(self, nombre, edad, saldo=3000):
        super().__init__(nombre, edad)
        self.__saldo = saldo

    def mostrar_rol(self):
        return f"Cliente: {self._nombre}"
    
    def get_saldo(self): return self.__saldo
    def set_saldo(self, monto): self.__saldo = monto

class Administrador(Persona):
    """Representa al administrador del sistema (Alex o Marcus)[cite: 49]."""
    def mostrar_rol(self):
        return f"Administrador: {self._nombre}"

class Producto:
    """Modelo para los productos de la vinatería[cite: 55]."""
    def __init__(self, id_p, nombre, tipo, precio, stock):
        self.id = id_p
        self.nombre = nombre
        self.tipo = tipo
        self.precio = precio
        self.stock = stock

class Venta:
    """Modelo para registrar las transacciones de venta[cite: 62]."""
    def __init__(self, cliente_id, total):
        self.cliente_id = cliente_id
        self.total = total

# --- 2. GESTIÓN DE BASE DE DATOS (CRUD y Excepciones)  ---

class Database:
    """Clase encargada de la persistencia de datos en SQLite."""
    def __init__(self):
        try:
            self.conn = sqlite3.connect("vinateria_a2.db")
            self.cursor = self.conn.cursor()
            self._crear_tablas()
        except sqlite3.Error as e:
            messagebox.showerror("Error de Conexión", f"No se pudo conectar a la BD: {e}")

    def _crear_tablas(self):
        """Crea las 4 tablas requeridas por la rúbrica."""
        try:
            self.cursor.execute("CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY, nombre TEXT, tipo TEXT, precio REAL, stock INTEGER)")
            self.cursor.execute("CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nombre TEXT, saldo REAL)")
            self.cursor.execute("CREATE TABLE IF NOT EXISTS ventas (id INTEGER PRIMARY KEY, cliente_id INTEGER, total REAL)")
            self.cursor.execute("CREATE TABLE IF NOT EXISTS auditoria (id INTEGER PRIMARY KEY, accion TEXT, fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error al crear tablas: {e}")

    def obtener_productos(self):
        """Consulta todos los productos (Operación Read del CRUD)."""
        try:
            self.cursor.execute("SELECT * FROM productos")
            return [Producto(*fila) for fila in self.cursor.fetchall()]
        except sqlite3.Error:
            return []

    def actualizar_stock(self, id_p, nuevo_stock):
        """Modifica el stock (Operación Update del CRUD)."""
        try:
            self.cursor.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, id_p))
            self.conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Error de BD", f"No se pudo actualizar el stock: {e}")

    def registrar_auditoria(self, mensaje):
        """Inserta registros en la tabla de auditoría (Operación Create del CRUD)."""
        try:
            self.cursor.execute("INSERT INTO auditoria (accion) VALUES (?)", (mensaje,))
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error en auditoría: {e}")

# --- 3. INTERFAZ GRÁFICA (Control de Calidad) ---

class AppVinateria:
    """Clase principal que integra la GUI y la lógica del sistema."""
    def __init__(self, root):
        self.db = Database()
        self.root = root
        self.root.title("Vinatería El A2 - Versión Final")
        self.root.geometry("650x550")
        self.root.configure(bg="#2C2C2C")

        # Configuración de usuario basada en el reporte [cite: 3]
        self.usuario = Cliente("Alejandro Guadalupe Robles García", 21) 
        
        self._configurar_estilos()
        self._crear_interfaz()

    def _configurar_estilos(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TNotebook", background="#2C2C2C", borderwidth=0)
        self.style.configure("Treeview", background="#3D3D3D", foreground="white")

    def _crear_interfaz(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(expand=1, fill="both", padx=10, pady=10)

        self.tab_tienda = tk.Frame(self.tabs, bg="#2C2C2C")
        self.tab_stock = tk.Frame(self.tabs, bg="#2C2C2C")

        self.tabs.add(self.tab_tienda, text=" 🛒 Venta ")
        self.tabs.add(self.tab_stock, text=" 📊 Inventario ")

        # Componentes de la interfaz
        panel = tk.LabelFrame(self.tab_tienda, text=" Punto de Venta ", bg="#2C2C2C", fg="white", padx=20, pady=20)
        panel.pack(pady=40, padx=20, fill="x")

        tk.Label(panel, text="Producto:", bg="#2C2C2C", fg="white").grid(row=0, column=0)
        self.cb_prod = ttk.Combobox(panel, state="readonly")
        self.cb_prod.grid(row=0, column=1, pady=10)

        tk.Label(panel, text="Cantidad:", bg="#2C2C2C", fg="white").grid(row=1, column=0)
        self.ent_cant = tk.Entry(panel)
        self.ent_cant.grid(row=1, column=1, pady=10)

        self.btn_compra = tk.Button(panel, text="COMPRAR", bg="#800020", fg="white", command=self.evento_comprar)
        self.btn_compra.grid(row=2, columnspan=2, pady=20, sticky="nsew")

        self.tabla = ttk.Treeview(self.tab_stock, columns=("Tipo", "Precio", "Stock"))
        self.tabla.heading("#0", text="Nombre")
        self.tabla.pack(pady=10, padx=10, fill="both")
        self.actualizar_tabla()

    def actualizar_tabla(self):
        """Refresca la información visual desde la base de datos."""
        for item in self.tabla.get_children(): self.tabla.delete(item)
        self.lista_productos = self.db.obtener_productos()
        self.cb_prod['values'] = [p.nombre for p in self.lista_productos]
        for p in self.lista_productos:
            self.tabla.insert("", "end", text=p.nombre, values=(p.tipo, f"${p.precio}", p.stock))

    def evento_comprar(self):
        """Maneja la lógica de compra con validaciones y excepciones."""
        prod_sel = self.cb_prod.get()
        cant_txt = self.ent_cant.get()

        if not prod_sel:
            messagebox.showwarning("Atención", "Seleccione un producto")
            return

        try:
            cantidad = int(cant_txt)
            if cantidad <= 0: raise ValueError("La cantidad debe ser positiva")

            for p in self.lista_productos:
                if p.nombre == prod_sel:
                    if p.stock >= cantidad:
                        total = p.precio * cantidad
                        if self.usuario.get_saldo() >= total:
                            p.stock -= cantidad
                            self.db.actualizar_stock(p.id, p.stock)
                            self.usuario.set_saldo(self.usuario.get_saldo() - total)
                            
                            # Registro de Auditoría
                            self.db.registrar_auditoria(f"ÉXITO: {p.nombre} x{cantidad}")
                            
                            messagebox.showinfo("Ticket", f"Venta Exitosa\nTotal: ${total}")
                            self.actualizar_tabla()
                        else:
                            messagebox.showerror("Error", "Saldo insuficiente")
                    else:
                        messagebox.showerror("Error", "No hay stock suficiente")
                    return
        except ValueError as e:
            messagebox.showerror("Dato Inválido", f"Error en cantidad: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppVinateria(root)
    root.mainloop()