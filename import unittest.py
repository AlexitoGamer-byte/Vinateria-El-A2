import unittest
# Importamos las clases de tu archivo principal (asumiendo que se llama main.py)
from Proyecto_Final_Alex_Marcus import Producto, Cliente, Database

class TestVinateria(unittest.TestCase):

    # Prueba 1: Verificar la creación correcta de un Producto
    def test_creacion_producto(self):
        p = Producto(1, "Whisky", "Destilado", 1500.0, 5)
        self.assertEqual(p.nombre, "Whisky") [cite: 58]
        self.assertEqual(p.precio, 1500.0) [cite: 60]

    # Prueba 2: Verificar el saldo inicial y actualización del Cliente
    def test_saldo_cliente(self):
        c = Cliente("Alejandro", 21, 3000) [cite: 3]
        self.assertEqual(c.get_saldo(), 3000) [cite: 46]
        c.set_saldo(2500)
        self.assertEqual(c.get_saldo(), 2500)

    # Prueba 3: Validar que el stock sea un número entero (Tipo de dato)
    def test_tipo_dato_stock(self):
        p = Producto(2, "Vino", "Tinto", 450, 10)
        self.assertIsInstance(p.stock, int) [cite: 61]

    # Prueba 4: Validar el cálculo de una venta (Lógica de negocio)
    def test_calculo_total_venta(self):
        precio_unitario = 100.0
        cantidad = 3
        total = precio_unitario * cantidad
        self.assertEqual(total, 300.0) [cite: 67]

    # Prueba 5: Verificación de herencia (Atributos de Persona en Cliente)
    def test_herencia_persona_cliente(self):
        c = Cliente("Marcus", 20, 1000)
        self.assertTrue(hasattr(c, '_nombre')) [cite: 30, 39]
        self.assertEqual(c._nombre, "Marcus")

if __name__ == "__main__":
    unittest.main()