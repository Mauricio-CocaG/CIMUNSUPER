"""
Controlador para la lógica de negocio de inventario
"""

from models import Producto

class InventarioController:
    """Controlador para gestionar inventario"""
    
    def __init__(self):
        self.producto_model = Producto()
    
    def obtener_todos_productos(self):
        """Obtiene todos los productos activos"""
        return self.producto_model.obtener_todos()
    
    def buscar_producto(self, termino):
        """Busca un producto"""
        return self.producto_model.buscar(termino)
    
    def obtener_producto_por_codigo(self, codigo):
        """Obtiene un producto por su código"""
        return self.producto_model.obtener_por_codigo(codigo)
    
    def obtener_productos_stock_bajo(self):
        """Obtiene productos con stock bajo"""
        return self.producto_model.obtener_productos_con_stock_bajo()
    
    def ajustar_stock(self, codigo, cantidad, tipo_movimiento, usuario_id, observacion=""):
        """Ajusta el stock de un producto"""
        if cantidad == 0:
            return False, "La cantidad debe ser diferente de cero"
        
        return self.producto_model.actualizar_stock(codigo, cantidad, tipo_movimiento, usuario_id, observacion)
    
    def crear_producto(self, datos):
        """Crea un nuevo producto"""
        return self.producto_model.crear_producto(datos)
    
    def actualizar_producto(self, codigo, datos):
        """Actualiza un producto existente"""
        return self.producto_model.actualizar_producto(codigo, datos)
    
    def desactivar_producto(self, codigo):
        """Desactiva un producto"""
        return self.producto_model.desactivar_producto(codigo)
    
    def obtener_resumen_inventario(self):
        """Obtiene un resumen del inventario"""
        productos = self.obtener_todos_productos()
        total_productos = len(productos)
        valor_inventario = sum(p['precio_compra'] * p['stock'] for p in productos)
        productos_stock_bajo = len(self.obtener_productos_stock_bajo())
        
        return {
            'total_productos': total_productos,
            'valor_inventario': valor_inventario,
            'productos_stock_bajo': productos_stock_bajo
        }