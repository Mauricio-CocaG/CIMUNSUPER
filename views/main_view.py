"""
Ventana principal del sistema - VERSIÓN CORREGIDA CON TAMAÑO FIJO
"""

import tkinter as tk
from tkinter import ttk, messagebox
from views.ventas_view import VentasView
from views.inventario_view import InventarioView

class MainView:
    def __init__(self, usuario):
        self.usuario = usuario
        self.ventana = tk.Tk()
        self.ventana.title(f"CIMUNR SUPER S.R.L. - Bienvenido, {usuario['nombre_completo']}")
        self.ventana.geometry("1300x750")  # Tamaño fijo para que se vea todo
        self.ventana.configure(bg='#f0f0f0')
        
        self.setup_ui()
    
    def setup_ui(self):
        # Barra de menú
        menubar = tk.Menu(self.ventana)
        self.ventana.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Cambiar Usuario", command=self.cambiar_usuario)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.salir)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Acerca de", command=self.acerca_de)
        
        # Frame superior con información
        top_frame = tk.Frame(self.ventana, bg='#2c3e50', height=50)
        top_frame.pack(fill=tk.X)
        top_frame.pack_propagate(False)
        
        tk.Label(top_frame, text=f"👤 Usuario: {self.usuario['nombre_completo']}", 
                bg='#2c3e50', fg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Label(top_frame, text=f"🔑 Rol: {self.usuario['rol']}", 
                bg='#2c3e50', fg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=10, pady=10)
        
        # Frame para pestañas
        notebook_frame = ttk.Frame(self.ventana)
        notebook_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Pestaña de Ventas - PASANDO EL FRAME CORRECTAMENTE
        self.ventas_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.ventas_frame, text="🛒 PUNTO DE VENTA")
        
        # Crear la vista de ventas con el frame correcto
        self.ventas_view = VentasView(self.ventas_frame, self.usuario)
        
        # Pestaña de Inventario
        self.inventario_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.inventario_frame, text="📦 INVENTARIO")
        self.inventario_view = InventarioView(self.inventario_frame, self.usuario)
        
        # Barra de estado
        self.status_bar = tk.Label(self.ventana, text="✅ Sistema listo", 
                                   bg='#34495e', fg='white', relief='sunken')
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.actualizar_estado()
    
    def actualizar_estado(self):
        try:
            from controllers import VentasController
            ventas_ctrl = VentasController()
            total_dia = ventas_ctrl.obtener_total_ventas_dia()
            self.status_bar.config(text=f"💰 Total ventas del día: Bs. {total_dia:.2f}")
        except:
            self.status_bar.config(text="✅ Sistema listo")
        self.ventana.after(30000, self.actualizar_estado)
    
    def cambiar_usuario(self):
        if messagebox.askyesno("Cerrar sesión", "¿Desea cerrar sesión?"):
            self.ventana.destroy()
            from views.login_view import LoginView
            login = LoginView(self.abrir_main)
            login.run()
    
    def abrir_main(self, usuario):
        main = MainView(usuario)
        main.run()
    
    def salir(self):
        if messagebox.askyesno("Salir", "¿Está seguro que desea salir?"):
            self.ventana.quit()
            self.ventana.destroy()
    
    def acerca_de(self):
        messagebox.showinfo("Acerca de", 
                           "CIMUNR SUPER S.R.L.\n"
                           "Sistema de Gestión Empresarial\n"
                           "Versión 1.0\n\n"
                           "Módulos:\n"
                           "- Punto de Venta (POS)\n"
                           "- Gestión de Inventarios")
    
    def run(self):
        self.ventana.mainloop()