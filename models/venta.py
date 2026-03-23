"""
Modelo para gestionar ventas - VERSIÓN CORREGIDA CON ACTUALIZACIÓN DE INVENTARIO
"""

from database.conexion import Database
from datetime import datetime

class Venta:
    """Clase para manejar operaciones relacionadas con ventas"""
    
    def __init__(self):
        self.db = Database()
    
    def generar_numero_factura(self):
        """Genera un número de factura único"""
        query = "SELECT MAX(id) as ultimo_id FROM ventas"
        resultado = self.db.fetch_one(query)
        if resultado and resultado['ultimo_id']:
            nuevo_numero = resultado['ultimo_id'] + 1
        else:
            nuevo_numero = 1
        return f"FAC-{nuevo_numero:06d}"
    
    def registrar_venta(self, carrito, total, metodo_pago, usuario_id):
        """
        Registra una venta completa con su detalle
        Retorna: (success, mensaje, numero_factura)
        """
        conn = self.db.get_connection()
        if not conn:
            return False, "Error de conexión", None
        
        try:
            cursor = conn.cursor()
            
            # Generar número de factura
            numero_factura = self.generar_numero_factura()
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            print(f"📝 Registrando venta - Factura: {numero_factura} - Total: Bs. {total}")
            
            # Insertar venta
            query_venta = """
                INSERT INTO ventas (numero_factura, fecha_hora, usuario_id, total, metodo_pago, estado)
                VALUES (?, ?, ?, ?, ?, 'COMPLETADA')
            """
            cursor.execute(query_venta, (numero_factura, fecha_actual, usuario_id, total, metodo_pago))
            venta_id = cursor.lastrowid
            
            # Insertar detalle y actualizar stock
            for item in carrito:
                # Normalizar código del producto
                codigo_producto = str(item['codigo']).strip()
                if codigo_producto.isdigit():
                    codigo_producto = codigo_producto.zfill(3)
                
                print(f"  📦 Procesando: {item['nombre']} x{item['cantidad']} (código: {codigo_producto})")
                
                # Insertar detalle
                query_detalle = """
                    INSERT INTO detalle_ventas (venta_id, producto_codigo, cantidad, precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                """
                cursor.execute(query_detalle, (venta_id, codigo_producto, item['cantidad'], 
                                              item['precio'], item['subtotal']))
                
                # Actualizar stock
                query_update_stock = "UPDATE productos SET stock = stock - ? WHERE codigo = ?"
                cursor.execute(query_update_stock, (item['cantidad'], codigo_producto))
                
                # Registrar movimiento de inventario
                query_mov = """
                    INSERT INTO movimientos_inventario 
                    (producto_codigo, tipo_movimiento, cantidad, fecha_hora, usuario_id, observacion)
                    VALUES (?, 'VENTA', ?, ?, ?, ?)
                """
                cursor.execute(query_mov, (codigo_producto, -item['cantidad'], fecha_actual, usuario_id, f"Venta {numero_factura}"))
            
            conn.commit()
            print(f"✅ Venta registrada exitosamente - Factura: {numero_factura}")
            return True, "Venta registrada exitosamente", numero_factura
            
        except Exception as e:
            conn.rollback()
            print(f"❌ Error al registrar venta: {str(e)}")
            return False, f"Error al registrar venta: {str(e)}", None
        finally:
            conn.close()
    
    def obtener_ventas_por_fecha(self, fecha_inicio, fecha_fin):
        """Obtiene ventas en un rango de fechas"""
        query = """
            SELECT v.*, u.nombre_completo as cajero
            FROM ventas v
            LEFT JOIN usuarios u ON v.usuario_id = u.id
            WHERE date(v.fecha_hora) BETWEEN ? AND ?
            ORDER BY v.fecha_hora DESC
        """
        return self.db.fetch_all(query, (fecha_inicio, fecha_fin))
    
    def obtener_ventas_del_dia(self):
        """Obtiene las ventas del día actual"""
        hoy = datetime.now().strftime("%Y-%m-%d")
        return self.obtener_ventas_por_fecha(hoy, hoy)
    
    def obtener_detalle_venta(self, venta_id):
        """Obtiene el detalle de una venta específica"""
        query = """
            SELECT dv.*, p.nombre as producto_nombre
            FROM detalle_ventas dv
            JOIN productos p ON dv.producto_codigo = p.codigo
            WHERE dv.venta_id = ?
        """
        return self.db.fetch_all(query, (venta_id,))
    
    def obtener_total_ventas_dia(self):
        """Obtiene el total de ventas del día"""
        ventas = self.obtener_ventas_del_dia()
        return sum(venta['total'] for venta in ventas)