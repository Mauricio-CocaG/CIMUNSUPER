"""
Vista del módulo de Punto de Venta - VERSIÓN COMPLETA Y FUNCIONAL
Con validación de stock, carrito a la derecha y botones visibles
"""

import tkinter as tk
from tkinter import ttk, messagebox
from controllers import VentasController

class VentasView:
    def __init__(self, parent, usuario):
        self.parent = parent
        self.usuario = usuario
        self.controller = VentasController()
        self.producto_seleccionado = None
        
        # Configurar el frame principal
        self.setup_ui()
        self.cargar_todos_los_productos()
    
    def setup_ui(self):
        # Frame principal con fondo claro
        main_frame = tk.Frame(self.parent, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ==================== COLUMNA IZQUIERDA ====================
        left_frame = tk.Frame(main_frame, bg='#f5f5f5')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Frame de búsqueda
        search_frame = tk.LabelFrame(left_frame, text="🔍 BUSCAR PRODUCTO", 
                                      font=('Arial', 10, 'bold'),
                                      bg='white', fg='#2c3e50')
        search_frame.pack(fill=tk.X, pady=(0, 10), padx=5)
        
        # Campo de búsqueda
        row1 = tk.Frame(search_frame, bg='white')
        row1.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(row1, text="Código/Nombre:", bg='white', font=('Arial', 9)).pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(row1, textvariable=self.search_var, font=('Arial', 10), width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.search_btn = tk.Button(row1, text="BUSCAR", command=self.buscar_producto,
                                    bg='#3498db', fg='white', font=('Arial', 9, 'bold'),
                                    cursor='hand2')
        self.search_btn.pack(side=tk.RIGHT)
        
        # Cantidad
        row2 = tk.Frame(search_frame, bg='white')
        row2.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(row2, text="Cantidad:", bg='white', font=('Arial', 9)).pack(side=tk.LEFT)
        self.cantidad_var = tk.IntVar(value=1)
        self.cantidad_spin = tk.Spinbox(row2, from_=1, to=999, textvariable=self.cantidad_var,
                                        width=8, font=('Arial', 10))
        self.cantidad_spin.pack(side=tk.LEFT, padx=5)
        tk.Label(row2, text="unidades", bg='white', font=('Arial', 9)).pack(side=tk.LEFT)
        
        # Frame de productos
        prod_frame = tk.LabelFrame(left_frame, text="📋 PRODUCTOS DISPONIBLES", 
                                    font=('Arial', 10, 'bold'),
                                    bg='white', fg='#2c3e50')
        prod_frame.pack(fill=tk.BOTH, expand=True, padx=5)
        
        # Treeview con scrollbar
        tree_container = tk.Frame(prod_frame, bg='white')
        tree_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ('codigo', 'nombre', 'precio', 'stock')
        self.productos_tree = ttk.Treeview(tree_container, columns=columns, show='headings', height=12)
        
        self.productos_tree.heading('codigo', text='CÓDIGO')
        self.productos_tree.heading('nombre', text='PRODUCTO')
        self.productos_tree.heading('precio', text='PRECIO (Bs)')
        self.productos_tree.heading('stock', text='STOCK')
        
        self.productos_tree.column('codigo', width=80, anchor='center')
        self.productos_tree.column('nombre', width=280)
        self.productos_tree.column('precio', width=90, anchor='center')
        self.productos_tree.column('stock', width=70, anchor='center')
        
        # Color para stock bajo
        self.productos_tree.tag_configure('stock_bajo', background='#ffe6e6')
        
        scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.productos_tree.yview)
        self.productos_tree.configure(yscrollcommand=scrollbar.set)
        
        self.productos_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')
        
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)
        
        # Botón AGREGAR
        self.agregar_btn = tk.Button(prod_frame, text="➕ AGREGAR AL CARRITO", 
                                     command=self.agregar_al_carrito,
                                     bg='#2196F3', fg='white', 
                                     font=('Arial', 11, 'bold'),
                                     height=2, cursor='hand2')
        self.agregar_btn.pack(fill=tk.X, padx=5, pady=10)
        
        # Instrucción
        tk.Label(prod_frame, text="👉 Seleccione un producto (clic) y presione AGREGAR", 
                bg='white', fg='#7f8c8d', font=('Arial', 8)).pack(pady=(0, 5))
        
        # Bind selección
        self.productos_tree.bind('<<TreeviewSelect>>', self.on_producto_seleccionado)
        self.search_entry.bind('<Return>', lambda e: self.buscar_producto())
        
        # ==================== COLUMNA DERECHA ====================
        right_frame = tk.Frame(main_frame, bg='#f5f5f5')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Frame del carrito
        carrito_frame = tk.LabelFrame(right_frame, text="🛒 CARRITO DE COMPRAS", 
                                       font=('Arial', 10, 'bold'),
                                       bg='white', fg='#2c3e50')
        carrito_frame.pack(fill=tk.BOTH, expand=True, padx=5)
        
        # Treeview carrito
        carrito_container = tk.Frame(carrito_frame, bg='white')
        carrito_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        carrito_columns = ('producto', 'cantidad', 'precio', 'subtotal')
        self.carrito_tree = ttk.Treeview(carrito_container, columns=carrito_columns, show='headings', height=8)
        
        self.carrito_tree.heading('producto', text='PRODUCTO')
        self.carrito_tree.heading('cantidad', text='CANT')
        self.carrito_tree.heading('precio', text='PRECIO')
        self.carrito_tree.heading('subtotal', text='SUBTOTAL')
        
        self.carrito_tree.column('producto', width=180)
        self.carrito_tree.column('cantidad', width=60, anchor='center')
        self.carrito_tree.column('precio', width=70, anchor='center')
        self.carrito_tree.column('subtotal', width=90, anchor='center')
        
        carrito_scroll = ttk.Scrollbar(carrito_container, orient=tk.VERTICAL, command=self.carrito_tree.yview)
        self.carrito_tree.configure(yscrollcommand=carrito_scroll.set)
        
        self.carrito_tree.grid(row=0, column=0, sticky='nsew')
        carrito_scroll.grid(row=0, column=1, sticky='ns')
        
        carrito_container.grid_rowconfigure(0, weight=1)
        carrito_container.grid_columnconfigure(0, weight=1)
        
        # Botones del carrito
        btn_carrito = tk.Frame(carrito_frame, bg='white')
        btn_carrito.pack(fill=tk.X, padx=5, pady=5)
        
        self.eliminar_btn = tk.Button(btn_carrito, text="🗑️ ELIMINAR", 
                                      command=self.eliminar_del_carrito,
                                      bg='#e74c3c', fg='white', 
                                      font=('Arial', 9, 'bold'),
                                      width=12, cursor='hand2')
        self.eliminar_btn.pack(side=tk.LEFT, padx=2)
        
        self.vaciar_btn = tk.Button(btn_carrito, text="🧹 VACIAR", 
                                    command=self.vaciar_carrito,
                                    bg='#95a5a6', fg='white', 
                                    font=('Arial', 9, 'bold'),
                                    width=12, cursor='hand2')
        self.vaciar_btn.pack(side=tk.LEFT, padx=2)
        
        # Total
        total_frame = tk.Frame(carrito_frame, bg='white')
        total_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(total_frame, text="TOTAL:", bg='white', 
                font=('Arial', 14, 'bold')).pack(side=tk.LEFT)
        self.total_label = tk.Label(total_frame, text="Bs. 0.00", bg='white', 
                                    font=('Arial', 16, 'bold'), fg='#27ae60')
        self.total_label.pack(side=tk.RIGHT)
        
        # Método de pago
        pago_frame = tk.Frame(carrito_frame, bg='white')
        pago_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(pago_frame, text="Método de pago:", bg='white', 
                font=('Arial', 9, 'bold')).pack(side=tk.LEFT)
        
        self.metodo_pago_var = tk.StringVar(value="EFECTIVO")
        tk.Radiobutton(pago_frame, text="💵 Efectivo", variable=self.metodo_pago_var, 
                      value="EFECTIVO", bg='white').pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(pago_frame, text="💳 Tarjeta", variable=self.metodo_pago_var, 
                      value="TARJETA", bg='white').pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(pago_frame, text="🏦 Transferencia", variable=self.metodo_pago_var, 
                      value="TRANSFERENCIA", bg='white').pack(side=tk.LEFT, padx=5)
        
        # Botón CONFIRMAR
        self.confirmar_btn = tk.Button(carrito_frame, text="✅ CONFIRMAR VENTA", 
                                       command=self.confirmar_venta,
                                       bg='#27ae60', fg='white', 
                                       font=('Arial', 12, 'bold'),
                                       height=2, cursor='hand2')
        self.confirmar_btn.pack(fill=tk.X, padx=10, pady=10)
        
        # Estadísticas
        stats_frame = tk.LabelFrame(right_frame, text="📊 ESTADÍSTICAS DEL DÍA", 
                                     font=('Arial', 9, 'bold'),
                                     bg='white', fg='#2c3e50')
        stats_frame.pack(fill=tk.X, padx=5, pady=(10, 0))
        
        stats_inner = tk.Frame(stats_frame, bg='white')
        stats_inner.pack(fill=tk.X, padx=10, pady=5)
        
        self.total_dia_label = tk.Label(stats_inner, text="Ventas: Bs. 0.00", 
                                        bg='white', font=('Arial', 9))
        self.total_dia_label.pack(anchor='w')
        
        self.ventas_count_label = tk.Label(stats_inner, text="Facturas: 0", 
                                           bg='white', font=('Arial', 9))
        self.ventas_count_label.pack(anchor='w')
        
        self.actualizar_estadisticas()
    
    def actualizar_estadisticas(self):
        """Actualiza las estadísticas del día"""
        try:
            total_dia = self.controller.obtener_total_ventas_dia()
            ventas_dia = self.controller.obtener_ventas_del_dia()
            self.total_dia_label.config(text=f"Ventas: Bs. {total_dia:.2f}")
            self.ventas_count_label.config(text=f"Facturas: {len(ventas_dia)}")
        except Exception as e:
            print(f"Error actualizando estadísticas: {e}")
    
    def cargar_todos_los_productos(self):
        """Carga todos los productos al inicio"""
        try:
            productos = self.controller.buscar_producto("")
            for prod in productos:
                # Determinar si tiene stock bajo
                stock = prod['stock']
                stock_minimo = prod['stock_minimo']
                tags = ()
                if stock <= stock_minimo:
                    tags = ('stock_bajo',)
                
                self.productos_tree.insert('', tk.END, values=(
                    prod['codigo'], 
                    prod['nombre'], 
                    f"{prod['precio_venta']:.2f}", 
                    stock
                ), tags=tags)
        except Exception as e:
            print(f"Error cargando productos: {e}")
    
    def buscar_producto(self):
        """Busca productos por término"""
        termino = self.search_var.get().strip()
        
        # Limpiar lista
        for item in self.productos_tree.get_children():
            self.productos_tree.delete(item)
        
        if not termino:
            self.cargar_todos_los_productos()
            return
        
        try:
            resultados = self.controller.buscar_producto(termino)
            
            for prod in resultados:
                stock = prod['stock']
                stock_minimo = prod['stock_minimo']
                tags = ()
                if stock <= stock_minimo:
                    tags = ('stock_bajo',)
                
                self.productos_tree.insert('', tk.END, values=(
                    prod['codigo'], 
                    prod['nombre'], 
                    f"{prod['precio_venta']:.2f}", 
                    stock
                ), tags=tags)
            
            if not resultados:
                self.productos_tree.insert('', tk.END, values=('', '❌ No se encontraron productos', '', ''))
        except Exception as e:
            print(f"Error buscando productos: {e}")
    
    def on_producto_seleccionado(self, event):
        """Cuando se selecciona un producto, lo guarda"""
        selection = self.productos_tree.selection()
        if selection:
            item = self.productos_tree.item(selection[0])
            valores = item['values']
            if valores and valores[0] and valores[0] != '❌ No se encontraron productos':
                try:
                    self.producto_seleccionado = {
                        'codigo': valores[0],
                        'nombre': valores[1],
                        'precio': float(valores[2]),
                        'stock': valores[3]
                    }
                    print(f"✅ Seleccionado: {self.producto_seleccionado['nombre']} (Stock: {valores[3]})")
                except Exception as e:
                    print(f"Error seleccionando producto: {e}")
                    self.producto_seleccionado = None
    
    def agregar_al_carrito(self):
        """Agrega el producto seleccionado al carrito con validación"""
        if self.producto_seleccionado is None:
            messagebox.showwarning("⚠️ Selección requerida", 
                                  "Seleccione un producto de la lista\n\n"
                                  "1. Haga clic en un producto\n"
                                  "2. Presione AGREGAR AL CARRITO")
            return
        
        codigo = self.producto_seleccionado['codigo']
        cantidad = self.cantidad_var.get()
        
        # Validar cantidad
        if cantidad <= 0:
            messagebox.showerror("❌ Error", "La cantidad debe ser mayor a 0")
            return
        
        if cantidad > 999:
            messagebox.showerror("❌ Error", "La cantidad máxima permitida es 999 unidades")
            return
        
        # Validar que no exceda el stock visible
        stock_disponible = self.producto_seleccionado['stock']
        if cantidad > stock_disponible:
            messagebox.showerror("❌ Stock insuficiente", 
                                f"Stock disponible: {stock_disponible} unidades\n"
                                f"Solicitaste: {cantidad} unidades\n\n"
                                f"Por favor reduce la cantidad.")
            return
        
        success, message = self.controller.agregar_al_carrito(codigo, cantidad)
        
        if success:
            self.actualizar_carrito()
            self.actualizar_estadisticas()
            # Actualizar stock en la lista de productos
            self.buscar_producto()
            messagebox.showinfo("✅ Éxito", message)
        else:
            messagebox.showerror("❌ Error", message)
    
    def actualizar_carrito(self):
        """Actualiza la vista del carrito"""
        # Limpiar carrito
        for item in self.carrito_tree.get_children():
            self.carrito_tree.delete(item)
        
        carrito = self.controller.obtener_carrito()
        
        for item in carrito:
            self.carrito_tree.insert('', tk.END, values=(
                item['nombre'], 
                item['cantidad'],
                f"Bs. {item['precio']:.2f}",
                f"Bs. {item['subtotal']:.2f}"
            ))
        
        total = self.controller.obtener_total_carrito()
        self.total_label.config(text=f"Bs. {total:.2f}")
        
        if not carrito:
            self.carrito_tree.insert('', tk.END, values=('🛒 Carrito vacío', '', '', ''))
    
    def eliminar_del_carrito(self):
        """Elimina el producto seleccionado del carrito"""
        selection = self.carrito_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️ Selección requerida", 
                                  "Seleccione un producto del carrito para eliminar")
            return
        
        # Obtener índices
        indices = []
        for item in selection:
            indices.append(self.carrito_tree.index(item))
        
        # Eliminar de atrás hacia adelante
        for idx in sorted(indices, reverse=True):
            self.controller.eliminar_del_carrito(idx)
        
        self.actualizar_carrito()
        self.actualizar_estadisticas()
        self.buscar_producto()  # Actualizar stock en lista de productos
    
    def vaciar_carrito(self):
        """Vacía todo el carrito"""
        if not self.controller.obtener_carrito():
            messagebox.showinfo("Info", "El carrito ya está vacío")
            return
        
        if messagebox.askyesno("Confirmar", "¿Vaciar todo el carrito?"):
            self.controller.vaciar_carrito()
            self.actualizar_carrito()
            self.buscar_producto()  # Actualizar stock
    
    def confirmar_venta(self):
        """Confirma y registra la venta con validación final"""
        carrito = self.controller.obtener_carrito()
        
        if not carrito:
            messagebox.showwarning("⚠️ Carrito vacío", 
                                  "No hay productos en el carrito.\n\n"
                                  "1. Seleccione un producto\n"
                                  "2. Presione AGREGAR AL CARRITO\n"
                                  "3. Presione CONFIRMAR VENTA")
            return
        
        total = self.controller.obtener_total_carrito()
        metodo = self.metodo_pago_var.get()
        
        # Crear resumen detallado
        resumen = "📋 RESUMEN DE VENTA\n"
        resumen += "═" * 40 + "\n\n"
        
        for item in carrito:
            resumen += f"📦 {item['nombre']}\n"
            resumen += f"   {item['cantidad']} x Bs.{item['precio']:.2f} = Bs.{item['subtotal']:.2f}\n\n"
        
        resumen += "═" * 40 + "\n"
        resumen += f"💰 TOTAL: Bs. {total:.2f}\n"
        resumen += f"💳 MÉTODO: {metodo}\n"
        resumen += "═" * 40 + "\n\n"
        resumen += "¿Confirmar venta?"
        
        if messagebox.askyesno("Confirmar Venta", resumen):
            success, message, factura = self.controller.confirmar_venta(metodo, self.usuario['id'])
            
            if success:
                messagebox.showinfo("✅ VENTA EXITOSA", 
                                   f"{message}\n\n"
                                   f"📄 Factura N°: {factura}\n"
                                   f"💵 Total: Bs. {total:.2f}\n"
                                   f"💳 Método: {metodo}\n\n"
                                   f"¡Gracias por su compra!")
                self.actualizar_carrito()
                self.buscar_producto()
                self.actualizar_estadisticas()
            else:
                messagebox.showerror("❌ Error", message)