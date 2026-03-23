"""
Modelo para gestionar productos e inventario - VERSIÓN CORREGIDA
"""

from database.conexion import Database
from datetime import datetime

class Producto:
    """Clase para manejar operaciones relacionadas con productos"""
    
    def __init__(self):
        self.db = Database()
    
    def obtener_todos(self, solo_activos=True):
        """Obtiene todos los productos"""
        query = "SELECT * FROM productos"
        if solo_activos:
            query += " WHERE activo = 1"
        query += " ORDER BY nombre"
        return self.db.fetch_all(query)
    
    def obtener_por_codigo(self, codigo):
        """Obtiene un producto por su código - CON NORMALIZACIÓN"""
        # Normalizar código: convertir a string y asegurar 3 dígitos
        codigo_str = str(codigo).strip()
        
        # Si es numérico, formatear con 3 dígitos (001, 002, etc.)
        if codigo_str.isdigit():
            codigo_str = codigo_str.zfill(3)
        
        print(f"🔍 Buscando en BD producto con código normalizado: '{codigo_str}'")
        
        query = "SELECT * FROM productos WHERE codigo = ?"
        resultado = self.db.fetch_one(query, (codigo_str,))
        
        if resultado:
            print(f"✅ Producto encontrado: {resultado['nombre']} - Stock: {resultado['stock']}")
        else:
            print(f"❌ Producto NO encontrado con código: {codigo_str}")
        
        return resultado
    
    def buscar(self, termino):
        """Busca productos por código o nombre - CON NORMALIZACIÓN"""
        # Si el término es numérico, normalizar para buscar
        termino_normalizado = termino
        if termino and termino.isdigit():
            # Buscar tanto con el número como con formato 3 dígitos
            termino_zfill = termino.zfill(3)
            query = """
                SELECT * FROM productos 
                WHERE activo = 1 AND (codigo = ? OR codigo = ? OR nombre LIKE ?)
                ORDER BY nombre
            """
            termino_like = f"%{termino}%"
            return self.db.fetch_all(query, (termino, termino_zfill, termino_like))
        else:
            query = """
                SELECT * FROM productos 
                WHERE activo = 1 AND (codigo LIKE ? OR nombre LIKE ?)
                ORDER BY nombre
            """
            termino_like = f"%{termino}%"
            return self.db.fetch_all(query, (termino_like, termino_like))
    
    def actualizar_stock(self, codigo, cantidad, tipo_movimiento, usuario_id, observacion=""):
        """Actualiza el stock de un producto y registra el movimiento"""
        # Normalizar código
        codigo_str = str(codigo).strip()
        if codigo_str.isdigit():
            codigo_str = codigo_str.zfill(3)
        
        producto = self.obtener_por_codigo(codigo_str)
        if not producto:
            return False, f"Producto no encontrado (código: {codigo_str})"
        
        nuevo_stock = producto['stock'] + cantidad
        
        if nuevo_stock < 0:
            return False, f"Stock insuficiente. Stock actual: {producto['stock']}"
        
        # Actualizar stock
        query_update = "UPDATE productos SET stock = ? WHERE codigo = ?"
        self.db.execute_query(query_update, (nuevo_stock, codigo_str))
        
        # Registrar movimiento
        query_mov = """
            INSERT INTO movimientos_inventario 
            (producto_codigo, tipo_movimiento, cantidad, fecha_hora, usuario_id, observacion)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.execute_query(query_mov, (codigo_str, tipo_movimiento, cantidad, fecha_actual, usuario_id, observacion))
        
        print(f"📦 Stock actualizado: {producto['nombre']} - Antes: {producto['stock']} → Después: {nuevo_stock}")
        
        return True, "Stock actualizado correctamente"
    
    def obtener_productos_con_stock_bajo(self):
        """Obtiene productos con stock bajo"""
        query = """
            SELECT * FROM productos 
            WHERE activo = 1 AND stock <= stock_minimo
            ORDER BY (stock / stock_minimo) ASC
        """
        return self.db.fetch_all(query)
    
    def crear_producto(self, datos):
        """Crea un nuevo producto"""
        # Normalizar código
        codigo = str(datos[0]).strip()
        if codigo.isdigit():
            codigo = codigo.zfill(3)
        
        datos_normalizados = (codigo,) + datos[1:]
        
        query = """
            INSERT INTO productos 
            (codigo, nombre, categoria, precio_compra, precio_venta, stock, stock_minimo, 
             unidad_medida, ubicacion, fecha_vencimiento, activo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self.db.execute_query(query, datos_normalizados)
    
    def actualizar_producto(self, codigo, datos):
        """Actualiza un producto existente"""
        # Normalizar código
        codigo_str = str(codigo).strip()
        if codigo_str.isdigit():
            codigo_str = codigo_str.zfill(3)
        
        query = """
            UPDATE productos 
            SET nombre=?, categoria=?, precio_compra=?, precio_venta=?, 
                stock_minimo=?, unidad_medida=?, ubicacion=?, fecha_vencimiento=?
            WHERE codigo=?
        """
        return self.db.execute_query(query, (*datos, codigo_str))
    
    def desactivar_producto(self, codigo):
        """Desactiva un producto"""
        codigo_str = str(codigo).strip()
        if codigo_str.isdigit():
            codigo_str = codigo_str.zfill(3)
        
        query = "UPDATE productos SET activo = 0 WHERE codigo = ?"
        return self.db.execute_query(query, (codigo_str,))
    
    def obtener_resumen_inventario(self):
        """Obtiene un resumen del inventario"""
        productos = self.obtener_todos()
        total_productos = len(productos)
        valor_inventario = sum(p['precio_compra'] * p['stock'] for p in productos)
        productos_stock_bajo = len(self.obtener_productos_con_stock_bajo())
        
        return {
            'total_productos': total_productos,
            'valor_inventario': valor_inventario,
            'productos_stock_bajo': productos_stock_bajo
        }