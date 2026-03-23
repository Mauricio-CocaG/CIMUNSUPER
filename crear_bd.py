"""
Script para crear la base de datos del sistema CIMUNR SUPER S.R.L.
Ejecutar este archivo primero para inicializar la base de datos.
"""

import sqlite3
import os

# Crear directorio para la base de datos si no existe
if not os.path.exists('database'):
    os.makedirs('database')

# Ruta de la base de datos
DB_PATH = 'database/cimunr.db'

def crear_base_datos():
    """Crea todas las tablas necesarias para el sistema"""
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabla de USUARIOS (para autenticación)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            nombre_completo TEXT NOT NULL,
            rol TEXT NOT NULL,
            activo INTEGER DEFAULT 1
        )
    ''')
    
    # Tabla de PRODUCTOS
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            codigo TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            categoria TEXT,
            precio_compra REAL NOT NULL,
            precio_venta REAL NOT NULL,
            stock INTEGER NOT NULL,
            stock_minimo INTEGER NOT NULL,
            unidad_medida TEXT,
            ubicacion TEXT,
            fecha_vencimiento DATE,
            activo INTEGER DEFAULT 1
        )
    ''')
    
    # Tabla de VENTAS
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_factura TEXT UNIQUE NOT NULL,
            fecha_hora TEXT NOT NULL,
            usuario_id INTEGER,
            total REAL NOT NULL,
            metodo_pago TEXT,
            estado TEXT DEFAULT 'COMPLETADA',
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    ''')
    
    # Tabla de DETALLE_VENTAS
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detalle_ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            producto_codigo TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (venta_id) REFERENCES ventas(id),
            FOREIGN KEY (producto_codigo) REFERENCES productos(codigo)
        )
    ''')
    
    # Tabla de SUCURSALES
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sucursales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            direccion TEXT,
            telefono TEXT,
            activo INTEGER DEFAULT 1
        )
    ''')
    
    # Tabla de MOVIMIENTOS_INVENTARIO (para auditoría)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS movimientos_inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_codigo TEXT NOT NULL,
            tipo_movimiento TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            fecha_hora TEXT NOT NULL,
            usuario_id INTEGER,
            observacion TEXT,
            FOREIGN KEY (producto_codigo) REFERENCES productos(codigo),
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    ''')
    
    # Insertar datos de ejemplo
    
    # Usuario administrador
    cursor.execute('''
        INSERT OR IGNORE INTO usuarios (username, password, nombre_completo, rol)
        VALUES ('admin', 'admin123', 'Administrador del Sistema', 'ADMINISTRADOR')
    ''')
    
    # Usuario cajero
    cursor.execute('''
        INSERT OR IGNORE INTO usuarios (username, password, nombre_completo, rol)
        VALUES ('cajero1', 'cajero123', 'Juan Pérez', 'CAJERO')
    ''')
    
    # Sucursales
    sucursales = [
        ('Sucursal Norte', 'Queru Queru, Cochabamba', '44123456'),
        ('Sucursal Sur', 'Cala Cala, Cochabamba', '44789012'),
        ('Sucursal Central', 'Centro, Cochabamba', '44567890')
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO sucursales (nombre, direccion, telefono)
        VALUES (?, ?, ?)
    ''', sucursales)
    
    # Productos de ejemplo
    productos = [
        ('001', 'Arroz 1kg', 'Granos', 6.50, 8.50, 50, 10, 'KG', 'Estante A1', None, 1),
        ('002', 'Aceite 1L', 'Aceites', 9.00, 12.00, 30, 5, 'Litro', 'Estante B2', None, 1),
        ('003', 'Leche 1L', 'Lácteos', 5.00, 7.00, 20, 8, 'Litro', 'Refrigerador 1', '2025-06-30', 1),
        ('004', 'Azúcar 1kg', 'Granos', 4.50, 6.50, 40, 10, 'KG', 'Estante A2', None, 1),
        ('005', 'Harina 1kg', 'Granos', 3.80, 5.50, 35, 8, 'KG', 'Estante A3', None, 1),
        ('006', 'Coca Cola 2L', 'Bebidas', 8.00, 11.00, 45, 10, 'Litro', 'Estante C1', None, 1),
        ('007', 'Jabón en Polvo 1kg', 'Limpieza', 12.00, 16.50, 25, 5, 'KG', 'Estante D1', None, 1),
        ('008', 'Detergente Líquido', 'Limpieza', 9.50, 13.00, 30, 8, 'Litro', 'Estante D2', None, 1),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO productos (codigo, nombre, categoria, precio_compra, precio_venta, stock, stock_minimo, unidad_medida, ubicacion, fecha_vencimiento, activo)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', productos)
    
    conn.commit()
    conn.close()
    
    print("✅ Base de datos creada exitosamente en:", DB_PATH)
    print("📊 Tablas creadas:")
    print("   - usuarios")
    print("   - productos")
    print("   - ventas")
    print("   - detalle_ventas")
    print("   - sucursales")
    print("   - movimientos_inventario")
    print("\n👤 Usuarios de prueba:")
    print("   - admin / admin123 (Administrador)")
    print("   - cajero1 / cajero123 (Cajero)")

if __name__ == "__main__":
    crear_base_datos()