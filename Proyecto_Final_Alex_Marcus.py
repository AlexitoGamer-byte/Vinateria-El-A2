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
    def __init__(self, cliente, total):
        self.cliente = cliente
        self.total = total

# --- 2. INTERFAZ GRÁFICA CON ESTILO ---

class AppVinateria:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Gestión Vinatería 'El A2'")
        self.root.geometry("650x550")
        self.root.configure(bg="#2C2C2C") # Fondo oscuro elegante

        # Definición de Colores
        self.color_primario = "#800020" # Borgoña/Vino
        self.color_secundario = "#D4AF37" # Dorado
        self.color_fondo = "#2C2C2C"
        self.color_texto = "#FFFFFF"

        # Configuración de Estilos (ttk)
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TNotebook", background=self.color_fondo, borderwidth=0)
        self.style.configure("TNotebook.Tab", background="#444444", foreground="white", padding=[10, 5])
        self.style.map("TNotebook.Tab", background=[("selected", self.color_primario)])
        self.style.configure("Treeview", background="#3D3D3D", foreground="white", fieldbackground="#3D3D3D")
        self.style.map("Treeview", background=[("selected", self.color_secundario)], foreground=[("selected", "black")])

        # Datos
        self.productos = [
            Producto(1, "Vino Tinto Reserva", "Vino", 1200, 10),
            Producto(2, "Tequila Reposado", "Tequila", 950, 8),
            Producto(3, "Mezcal Artesanal", "Mezcal", 1100, 5)
        ]
        self.usuario = Cliente("Alejandro Robles", 21) # Usuario basado en el reporte [cite: 3]

        self._crear_interfaz()

    def _crear_interfaz(self):
        # 1. Pestañas (Navegación)
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(expand=1, fill="both", padx=10, pady=10)

        self.tab_tienda = tk.Frame(self.tabs, bg=self.color_fondo)
        self.tab_stock = tk.Frame(self.tabs, bg=self.color_fondo)

        self.tabs.add(self.tab_tienda, text=" 🍷 Realizar Compra ")
        self.tabs.add(self.tab_stock, text=" 📊 Inventario ")

        # --- PESTAÑA TIENDA ---
        header = tk.Label(self.tab_tienda, text="VINATERÍA EL A2", font=("Georgia", 24, "bold"), 
                          fg=self.color_secundario, bg=self.color_fondo)
        header.pack(pady=20)

        # 2. Panel de Venta
        panel = tk.LabelFrame(self.tab_tienda, text=" Caja de Cobro ", bg=self.color_fondo, 
                              fg=self.color_texto, font=("Arial", 10, "bold"), padx=20, pady=20)
        panel.pack(pady=10, padx=20, fill="x")

        tk.Label(panel, text=self.usuario.mostrar_rol(), bg=self.color_fondo, fg="lightgrey").grid(row=0, columnspan=2, pady=5)

        # 3. Componentes de entrada
        tk.Label(panel, text="Producto:", bg=self.color_fondo, fg=self.color_texto).grid(row=1, column=0, sticky="w")
        self.cb_prod = ttk.Combobox(panel, values=[p.nombre for p in self.productos], state="readonly")
        self.cb_prod.grid(row=1, column=1, pady=5)

        tk.Label(panel, text="Cantidad:", bg=self.color_fondo, fg=self.color_texto).grid(row=2, column=0, sticky="w")
        self.ent_cant = tk.Entry(panel, bg="#444444", fg="white", insertbackground="white")
        self.ent_cant.grid(row=2, column=1, pady=5)

        # 4. Botón con color personalizado
        self.btn_compra = tk.Button(panel, text="PROCESAR COMPRA", bg=self.color_primario, fg="white",
                                   font=("Arial", 10, "bold"), cursor="hand2", command=self.evento_comprar)
        self.btn_compra.grid(row=3, columnspan=2, pady=20, sticky="nsew")

        # --- PESTAÑA STOCK ---
        self._setup_inventario()

    def _setup_inventario(self):
        tk.Label(self.tab_stock, text="Control de Inventario", font=("Arial", 14), 
                 bg=self.color_fondo, fg=self.color_secundario).pack(pady=10)
        
        self.tabla = ttk.Treeview(self.tab_stock, columns=("Tipo", "Precio", "Stock"))
        self.tabla.heading("#0", text="Nombre")
        self.tabla.heading("Tipo", text="Tipo")
        self.tabla.heading("Precio", text="Precio")
        self.tabla.heading("Stock", text="Existencia")
        self.tabla.pack(pady=10, padx=10, fill="both")
        self.actualizar_tabla()

    def actualizar_tabla(self):
        for item in self.tabla.get_children(): self.tabla.delete(item)
        for p in self.productos:
            self.tabla.insert("", "end", text=p.nombre, values=(p.tipo, f"${p.precio}", p.stock))

    def evento_comprar(self):
        # Lógica de evento e interacción
        prod_sel = self.cb_prod.get()
        cant_txt = self.ent_cant.get()

        if not prod_sel or not cant_txt:
            messagebox.showwarning("Atención", "Seleccione un producto y cantidad.")
            return

        try:
            cantidad = int(cant_txt)
            for p in self.productos:
                if p.nombre == prod_sel:
                    if p.stock >= cantidad:
                        total = p.precio * cantidad
                        if self.usuario.get_saldo() >= total:
                            p.stock -= cantidad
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