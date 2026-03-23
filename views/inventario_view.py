"""
Vista del módulo de Gestión de Inventario - VERSIÓN CORREGIDA
"""

import tkinter as tk
from tkinter import ttk, messagebox
from controllers import InventarioController

class InventarioView:
    """Interfaz de gestión de inventario"""
    
    def __init__(self, parent, usuario):
        self.parent = parent
        self.usuario = usuario
        self.controller = InventarioController()
        self.producto_seleccionado = None
        
        # Configurar el frame principal
        main_frame = ttk.Frame(parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.setup_ui(main_frame)
        self.actualizar_lista_productos()
    
    def setup_ui(self, main_frame):
        """Configura la interfaz del inventario"""
        
        # Barra de herramientas
        toolbar = ttk.Frame(main_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(toolbar, text="➕ Nuevo Producto", command=self.nuevo_producto).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="✏️ Editar Producto", command=self.editar_producto).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🗑️ Desactivar", command=self.desactivar_producto).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📊 Ajustar Stock", command=self.ajustar_stock).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🔄 Actualizar", command=self.actualizar_lista_productos).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # Buscador
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.buscar_productos())
        
        # Frame para resumen
        resumen_frame = ttk.LabelFrame(main_frame, text="Resumen de Inventario", padding=5)
        resumen_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.resumen_labels = {}
        for i, (label, col) in enumerate([("Total Productos:", 0), ("Valor del Inventario:", 1), 
                                          ("Productos con Stock Bajo:", 2)]):
            ttk.Label(resumen_frame, text=label).grid(row=0, column=col*2, padx=10, sticky=tk.W)
            self.resumen_labels[label] = ttk.Label(resumen_frame, text="...", font=('Arial', 10, 'bold'))
            self.resumen_labels[label].grid(row=0, column=col*2+1, padx=10, sticky=tk.W)
        
        # Frame para Treeview con scroll
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview de productos
        columns = ('codigo', 'nombre', 'categoria', 'stock', 'stock_minimo', 'precio_compra', 'precio_venta', 'ubicacion')
        self.productos_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        self.productos_tree.heading('codigo', text='Código')
        self.productos_tree.heading('nombre', text='Producto')
        self.productos_tree.heading('categoria', text='Categoría')
        self.productos_tree.heading('stock', text='Stock')
        self.productos_tree.heading('stock_minimo', text='Stock Mín.')
        self.productos_tree.heading('precio_compra', text='Precio Compra')
        self.productos_tree.heading('precio_venta', text='Precio Venta')
        self.productos_tree.heading('ubicacion', text='Ubicación')
        
        self.productos_tree.column('codigo', width=80)
        self.productos_tree.column('nombre', width=200)
        self.productos_tree.column('categoria', width=100)
        self.productos_tree.column('stock', width=80)
        self.productos_tree.column('stock_minimo', width=80)
        self.productos_tree.column('precio_compra', width=100)
        self.productos_tree.column('precio_venta', width=100)
        self.productos_tree.column('ubicacion', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.productos_tree.yview)
        self.productos_tree.configure(yscrollcommand=scrollbar.set)
        
        self.productos_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Color coding para stock bajo
        self.productos_tree.tag_configure('stock_bajo', background='#ffcccc')
        
        # Bind selección
        self.productos_tree.bind('<<TreeviewSelect>>', self.on_select_producto)
    
    def actualizar_lista_productos(self):
        """Actualiza la lista de productos en el treeview"""
        # Limpiar
        for item in self.productos_tree.get_children():
            self.productos_tree.delete(item)
        
        # Obtener productos
        productos = self.controller.obtener_todos_productos()
        
        print(f"📊 Actualizando inventario - {len(productos)} productos encontrados")
        
        # Mostrar
        for prod in productos:
            tags = ()
            if prod['stock'] <= prod['stock_minimo']:
                tags = ('stock_bajo',)
            
            self.productos_tree.insert('', tk.END, values=(
                prod['codigo'], prod['nombre'], prod['categoria'] or '',
                prod['stock'], prod['stock_minimo'],
                f"Bs. {prod['precio_compra']:.2f}",
                f"Bs. {prod['precio_venta']:.2f}",
                prod['ubicacion'] or ''
            ), tags=tags)
        
        # Actualizar resumen
        resumen = self.controller.obtener_resumen_inventario()
        self.resumen_labels["Total Productos:"].config(text=str(resumen['total_productos']))
        self.resumen_labels["Valor del Inventario:"].config(text=f"Bs. {resumen['valor_inventario']:.2f}")
        self.resumen_labels["Productos con Stock Bajo:"].config(text=str(resumen['productos_stock_bajo']))
    
    def buscar_productos(self):
        """Busca productos por término"""
        termino = self.search_var.get().strip()
        if not termino:
            self.actualizar_lista_productos()
            return
        
        # Limpiar
        for item in self.productos_tree.get_children():
            self.productos_tree.delete(item)
        
        # Buscar
        productos = self.controller.buscar_producto(termino)
        
        for prod in productos:
            tags = ()
            if prod['stock'] <= prod['stock_minimo']:
                tags = ('stock_bajo',)
            
            self.productos_tree.insert('', tk.END, values=(
                prod['codigo'], prod['nombre'], prod['categoria'] or '',
                prod['stock'], prod['stock_minimo'],
                f"Bs. {prod['precio_compra']:.2f}",
                f"Bs. {prod['precio_venta']:.2f}",
                prod['ubicacion'] or ''
            ), tags=tags)
    
    def on_select_producto(self, event):
        """Maneja la selección de un producto"""
        selection = self.productos_tree.selection()
        if selection:
            self.producto_seleccionado = self.productos_tree.item(selection[0])['values']
    
    def nuevo_producto(self):
        """Abre ventana para crear nuevo producto"""
        self.ventana_producto()
    
    def editar_producto(self):
        """Edita el producto seleccionado"""
        if not hasattr(self, 'producto_seleccionado') or not self.producto_seleccionado:
            messagebox.showwarning("Selección requerida", "Seleccione un producto para editar")
            return
        
        self.ventana_producto(editar=True, datos=self.producto_seleccionado)
    
    def desactivar_producto(self):
        """Desactiva el producto seleccionado"""
        if not hasattr(self, 'producto_seleccionado') or not self.producto_seleccionado:
            messagebox.showwarning("Selección requerida", "Seleccione un producto para desactivar")
            return
        
        codigo = self.producto_seleccionado[0]
        nombre = self.producto_seleccionado[1]
        
        if messagebox.askyesno("Confirmar", f"¿Desea desactivar el producto '{nombre}'?"):
            self.controller.desactivar_producto(codigo)
            messagebox.showinfo("Éxito", "Producto desactivado correctamente")
            self.actualizar_lista_productos()
    
    def ajustar_stock(self):
        """Abre ventana para ajustar stock"""
        if not hasattr(self, 'producto_seleccionado') or not self.producto_seleccionado:
            messagebox.showwarning("Selección requerida", "Seleccione un producto para ajustar stock")
            return
        
        self.ventana_ajuste_stock()
    
    def ventana_producto(self, editar=False, datos=None):
        """Ventana para crear/editar producto"""
        ventana = tk.Toplevel(self.parent)
        ventana.title("Editar Producto" if editar else "Nuevo Producto")
        ventana.geometry("500x600")
        ventana.transient(self.parent)
        ventana.grab_set()
        
        frame = ttk.Frame(ventana, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Campos del formulario
        campos = [
            ('codigo', 'Código:*', 0),
            ('nombre', 'Nombre:*', 1),
            ('categoria', 'Categoría:', 2),
            ('precio_compra', 'Precio Compra:*', 3),
            ('precio_venta', 'Precio Venta:*', 4),
            ('stock', 'Stock Inicial:', 5),
            ('stock_minimo', 'Stock Mínimo:*', 6),
            ('unidad_medida', 'Unidad Medida:', 7),
            ('ubicacion', 'Ubicación:', 8),
        ]
        
        entries = {}
        for campo, label, row in campos:
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(frame, width=40)
            entry.grid(row=row, column=1, pady=5)
            entries[campo] = entry
        
        # Si es edición, cargar datos
        if editar and datos:
            entries['codigo'].insert(0, datos[0])
            entries['codigo'].config(state='readonly')
            entries['nombre'].insert(0, datos[1])
            entries['categoria'].insert(0, datos[2] if datos[2] else '')
            # Los precios vienen con formato "Bs. X.XX", extraer número
            precio_compra = datos[5].replace('Bs. ', '') if datos[5] else '0'
            precio_venta = datos[6].replace('Bs. ', '') if datos[6] else '0'
            entries['precio_compra'].insert(0, precio_compra)
            entries['precio_venta'].insert(0, precio_venta)
            entries['stock'].insert(0, datos[3])
            entries['stock'].config(state='readonly')
            entries['stock_minimo'].insert(0, datos[4])
            entries['unidad_medida'].insert(0, '')
            entries['ubicacion'].insert(0, datos[7] if datos[7] else '')
        else:
            entries['stock'].insert(0, '0')
        
        def guardar():
            try:
                codigo = entries['codigo'].get().strip()
                nombre = entries['nombre'].get().strip()
                categoria = entries['categoria'].get().strip()
                precio_compra = float(entries['precio_compra'].get())
                precio_venta = float(entries['precio_venta'].get())
                stock = int(entries['stock'].get())
                stock_minimo = int(entries['stock_minimo'].get())
                unidad_medida = entries['unidad_medida'].get().strip()
                ubicacion = entries['ubicacion'].get().strip()
                
                if not codigo or not nombre:
                    messagebox.showwarning("Campos requeridos", "Código y Nombre son obligatorios")
                    return
                
                if precio_compra <= 0 or precio_venta <= 0:
                    messagebox.showwarning("Precios inválidos", "Los precios deben ser mayores a 0")
                    return
                
                if stock_minimo < 0:
                    messagebox.showwarning("Stock mínimo inválido", "El stock mínimo no puede ser negativo")
                    return
                
                datos_producto = (codigo, nombre, categoria, precio_compra, precio_venta, 
                                 stock, stock_minimo, unidad_medida, ubicacion, None, 1)
                
                if editar:
                    self.controller.actualizar_producto(codigo, (nombre, categoria, precio_compra, 
                                                                 precio_venta, stock_minimo, 
                                                                 unidad_medida, ubicacion, None))
                    messagebox.showinfo("Éxito", "Producto actualizado correctamente")
                else:
                    self.controller.crear_producto(datos_producto)
                    messagebox.showinfo("Éxito", "Producto creado correctamente")
                
                ventana.destroy()
                self.actualizar_lista_productos()
                
            except ValueError:
                messagebox.showerror("Error", "Por favor ingrese valores numéricos válidos")
        
        ttk.Button(frame, text="Guardar", command=guardar).grid(row=10, column=0, columnspan=2, pady=20)
        ttk.Button(frame, text="Cancelar", command=ventana.destroy).grid(row=11, column=0, columnspan=2)
    
    def ventana_ajuste_stock(self):
        """Ventana para ajustar stock de un producto"""
        ventana = tk.Toplevel(self.parent)
        ventana.title("Ajustar Stock")
        ventana.geometry("400x300")
        ventana.transient(self.parent)
        ventana.grab_set()
        
        frame = ttk.Frame(ventana, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Mostrar producto
        ttk.Label(frame, text="Producto:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Label(frame, text=self.producto_seleccionado[1], font=('Arial', 10, 'bold')).grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(frame, text="Stock Actual:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Label(frame, text=str(self.producto_seleccionado[3]), font=('Arial', 10)).grid(row=1, column=1, sticky=tk.W)
        
        ttk.Label(frame, text="Tipo de Movimiento:").grid(row=2, column=0, sticky=tk.W, pady=5)
        tipo_var = tk.StringVar(value="AUMENTO")
        ttk.Radiobutton(frame, text="Aumentar (+)", variable=tipo_var, value="AUMENTO").grid(row=2, column=1, sticky=tk.W)
        ttk.Radiobutton(frame, text="Disminuir (-)", variable=tipo_var, value="DISMINUCION").grid(row=3, column=1, sticky=tk.W)
        
        ttk.Label(frame, text="Cantidad:").grid(row=4, column=0, sticky=tk.W, pady=5)
        cantidad_var = tk.IntVar(value=0)
        ttk.Spinbox(frame, from_=1, to=9999, textvariable=cantidad_var, width=20).grid(row=4, column=1, pady=5)
        
        ttk.Label(frame, text="Observación:").grid(row=5, column=0, sticky=tk.W, pady=5)
        observacion_entry = ttk.Entry(frame, width=30)
        observacion_entry.grid(row=5, column=1, pady=5)
        
        def aplicar_ajuste():
            try:
                cantidad = cantidad_var.get()
                tipo = tipo_var.get()
                observacion = observacion_entry.get().strip()
                
                if cantidad <= 0:
                    messagebox.showwarning("Cantidad inválida", "La cantidad debe ser mayor a 0")
                    return
                
                if tipo == "DISMINUCION":
                    cantidad = -cantidad
                
                success, message = self.controller.ajustar_stock(
                    self.producto_seleccionado[0], cantidad, "AJUSTE", 
                    self.usuario['id'], observacion
                )
                
                if success:
                    messagebox.showinfo("Éxito", message)
                    ventana.destroy()
                    self.actualizar_lista_productos()
                else:
                    messagebox.showerror("Error", message)
                    
            except ValueError:
                messagebox.showerror("Error", "Cantidad inválida")
        
        ttk.Button(frame, text="Aplicar Ajuste", command=aplicar_ajuste).grid(row=6, column=0, columnspan=2, pady=20)
        ttk.Button(frame, text="Cancelar", command=ventana.destroy).grid(row=7, column=0, columnspan=2)