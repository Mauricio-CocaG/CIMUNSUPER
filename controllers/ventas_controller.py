"""
Controlador para la lógica de negocio de ventas - CON VALIDACIÓN MEJORADA
"""

from models import Producto, Venta

class VentasController:
    """Controlador para gestionar ventas"""
    
    def __init__(self):
        self.producto_model = Producto()
        self.venta_model = Venta()
        self.carrito = []
    
    def buscar_producto(self, termino):
        """Busca un producto por código o nombre"""
        return self.producto_model.buscar(termino)
    
    def agregar_al_carrito(self, codigo, cantidad):
        """Agrega un producto al carrito de compras con validación mejorada"""
        # Validar cantidad
        if cantidad <= 0:
            return False, "⚠️ La cantidad debe ser mayor a 0"
        
        # Normalizar código
        codigo_str = str(codigo).strip()
        if codigo_str.isdigit():
            codigo_str = codigo_str.zfill(3)
        
        print(f"🔍 Buscando producto con código: '{codigo_str}'")
        
        producto = self.producto_model.obtener_por_codigo(codigo_str)
        
        if not producto:
            return False, f"❌ Producto no encontrado (código: {codigo_str})"
        
        # Calcular cantidad total en carrito
        cantidad_en_carrito = 0
        for item in self.carrito:
            if item['codigo'] == codigo_str:
                cantidad_en_carrito = item['cantidad']
                break
        
        cantidad_total = cantidad_en_carrito + cantidad
        
        print(f"📦 Producto: {producto['nombre']}")
        print(f"   Stock disponible: {producto['stock']}")
        print(f"   En carrito actual: {cantidad_en_carrito}")
        print(f"   Solicitado: {cantidad}")
        print(f"   Total a vender: {cantidad_total}")
        
        # Validación estricta de stock
        if cantidad_total > producto['stock']:
            disponible = producto['stock'] - cantidad_en_carrito
            return False, f"❌ Stock insuficiente\n\n📦 Producto: {producto['nombre']}\n📊 Stock disponible: {producto['stock']} unidades\n🛒 En carrito: {cantidad_en_carrito}\n✨ Disponible para agregar: {disponible}\n\nSolicitaste: {cantidad} unidades"
        
        # Verificar si ya está en el carrito
        for item in self.carrito:
            if item['codigo'] == codigo_str:
                item['cantidad'] = cantidad_total
                item['subtotal'] = item['cantidad'] * item['precio']
                print(f"✅ Producto actualizado en carrito: {item['nombre']} x{item['cantidad']}")
                return True, f"✅ Actualizado: {producto['nombre']} x{cantidad_total} (Total: Bs. {item['subtotal']:.2f})"
        
        # Agregar nuevo item
        self.carrito.append({
            'codigo': codigo_str,
            'nombre': producto['nombre'],
            'cantidad': cantidad,
            'precio': producto['precio_venta'],
            'subtotal': cantidad * producto['precio_venta']
        })
        
        print(f"✅ Producto agregado al carrito: {producto['nombre']} x{cantidad}")
        return True, f"✅ Agregado: {producto['nombre']} x{cantidad} = Bs. {cantidad * producto['precio_venta']:.2f}"
    
    def eliminar_del_carrito(self, indice):
        """Elimina un producto del carrito"""
        if 0 <= indice < len(self.carrito):
            producto = self.carrito[indice]['nombre']
            del self.carrito[indice]
            print(f"🗑️ Producto eliminado del carrito: {producto}")
            return True, "Producto eliminado"
        return False, "Índice inválido"
    
    def obtener_carrito(self):
        """Obtiene el contenido del carrito"""
        return self.carrito
    
    def obtener_total_carrito(self):
        """Calcula el total del carrito"""
        return sum(item['subtotal'] for item in self.carrito)
    
    def vaciar_carrito(self):
        """Vacía el carrito de compras"""
        self.carrito = []
        print("🧹 Carrito vaciado")
    
    def confirmar_venta(self, metodo_pago, usuario_id):
        """Confirma y registra la venta con validación final de stock"""
        if not self.carrito:
            return False, "⚠️ El carrito está vacío", None
        
        # Validación final de stock antes de confirmar
        for item in self.carrito:
            producto = self.producto_model.obtener_por_codigo(item['codigo'])
            if not producto:
                return False, f"❌ Producto no encontrado: {item['nombre']}", None
            
            if item['cantidad'] > producto['stock']:
                return False, f"❌ Stock insuficiente para '{item['nombre']}'\n\n📦 Stock disponible: {producto['stock']}\n🛒 Solicitado: {item['cantidad']}\n✨ Faltan: {item['cantidad'] - producto['stock']} unidades", None
        
        total = self.obtener_total_carrito()
        print(f"💰 Confirmando venta - Total: Bs. {total} - Método: {metodo_pago}")
        
        success, message, factura = self.venta_model.registrar_venta(
            self.carrito, total, metodo_pago, usuario_id
        )
        
        if success:
            print(f"✅ Venta registrada - Factura: {factura}")
            self.vaciar_carrito()
        else:
            print(f"❌ Error al registrar venta: {message}")
        
        return success, message, factura
    
    def obtener_ventas_del_dia(self):
        """Obtiene las ventas del día actual"""
        return self.venta_model.obtener_ventas_del_dia()
    
    def obtener_total_ventas_dia(self):
        """Obtiene el total vendido en el día"""
        return self.venta_model.obtener_total_ventas_dia()