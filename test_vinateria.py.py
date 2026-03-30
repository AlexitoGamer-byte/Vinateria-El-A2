import unittest
# Importamos las clases de tu archivo principal (asumiendo que se llama main.py)
from Proyecto_Final_Alex_Marcus import Producto, Cliente, Database

class TestVinateria(unittest.TestCase):

    # Prueba 1: Creación de Producto
    def test_creacion_producto(self):
        p = Producto(1, "Whisky", "Destilado", 1500.0, 5)
        self.assertEqual(p.nombre, "Whisky")
        self.assertEqual(p.precio, 1500.0)

    # Prueba 2: Saldo del Cliente
    def test_saldo_cliente(self):
        c = Cliente("Alejandro", 21, 3000)
        self.assertEqual(c.get_saldo(), 3000)
        c.set_saldo(2500)
        self.assertEqual(c.get_saldo(), 2500)

    # Prueba 3: Tipo de dato en Stock
    def test_tipo_dato_stock(self):
        p = Producto(2, "Vino", "Tinto", 450, 10)
        self.assertIsInstance(p.stock, int)

    # Prueba 4: Lógica de cálculo
    def test_calculo_total_venta(self):
        precio_unitario = 100.0
        cantidad = 3
        total = precio_unitario * cantidad
        self.assertEqual(total, 300.0)

    # Prueba 5: Herencia
    def test_herencia_persona_cliente(self):
        c = Cliente("Marcus", 20, 1000)
        self.assertTrue(hasattr(c, '_nombre'))
        self.assertEqual(c._nombre, "Marcus")

if __name__ == "__main__":
    unittest.main()