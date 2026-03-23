"""
Ventana de inicio de sesión - VERSIÓN CORREGIDA
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database.conexion import Database

class LoginView:
    def __init__(self, on_login_success):
        self.on_login_success = on_login_success
        self.ventana = tk.Tk()
        self.ventana.title("CIMUNR SUPER S.R.L. - Inicio de Sesión")
        self.ventana.geometry("450x350")
        self.ventana.resizable(False, False)
        self.ventana.eval('tk::PlaceWindow . center')
        self.setup_ui()
    
    def setup_ui(self):
        main_frame = ttk.Frame(self.ventana, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Logo y título
        titulo = ttk.Label(main_frame, text="CIMUNR SUPER S.R.L.", 
                          font=('Arial', 18, 'bold'))
        titulo.pack(pady=10)
        
        subtitulo = ttk.Label(main_frame, text="Sistema de Gestión Empresarial", 
                             font=('Arial', 10))
        subtitulo.pack(pady=(0, 30))
        
        # Formulario
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(form_frame, text="Usuario:", font=('Arial', 11)).grid(row=0, column=0, sticky=tk.W, pady=10)
        self.username_var = tk.StringVar()
        self.username_entry = ttk.Entry(form_frame, textvariable=self.username_var, 
                                        font=('Arial', 11), width=30)
        self.username_entry.grid(row=0, column=1, pady=10, padx=10)
        self.username_entry.focus()
        
        ttk.Label(form_frame, text="Contraseña:", font=('Arial', 11)).grid(row=1, column=0, sticky=tk.W, pady=10)
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(form_frame, textvariable=self.password_var, 
                                        show="*", font=('Arial', 11), width=30)
        self.password_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Botón
        self.login_btn = tk.Button(form_frame, text="INGRESAR", command=self.login,
                                   bg='#4CAF50', fg='white', font=('Arial', 12, 'bold'),
                                   height=2, width=20)
        self.login_btn.grid(row=2, column=0, columnspan=2, pady=30)
        
        # Bind Enter
        self.password_entry.bind('<Return>', lambda event: self.login())
        self.username_entry.bind('<Return>', lambda event: self.password_entry.focus())
    
    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get()
        
        if not username or not password:
            messagebox.showwarning("Campos vacíos", "Por favor ingrese usuario y contraseña")
            return
        
        db = Database()
        query = "SELECT * FROM usuarios WHERE username = ? AND password = ? AND activo = 1"
        usuario = db.fetch_one(query, (username, password))
        
        if usuario:
            self.ventana.destroy()
            self.on_login_success(usuario)
        else:
            messagebox.showerror("Error de autenticación", "Usuario o contraseña incorrectos")
            self.password_var.set("")
            self.username_entry.focus()
    
    def run(self):
        self.ventana.mainloop()