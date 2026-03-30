import sqlite3

# Esto crea el archivo 'vinateria_a2.db' en la misma carpeta que tu script
conexion = sqlite3.connect("vinateria_a2.db")
print("¡Base de datos creada y conectada con éxito!")
conexion.close()