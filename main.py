"""
Sistema de Gestión Empresarial CIMUNR SUPER S.R.L.
Punto de entrada principal de la aplicación
"""

import sys
import os

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Función principal del sistema"""
    
    # Importar después de configurar el path
    from views.login_view import LoginView
    import crear_bd
    
    # Verificar si la base de datos existe
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'cimunr.db')
    if not os.path.exists(db_path):
        print("Base de datos no encontrada. Creando...")
        crear_bd.crear_base_datos()
    
    def abrir_main(usuario):
        """Abre la ventana principal después del login"""
        from views.main_view import MainView
        main_view = MainView(usuario)
        main_view.run()
    
    # Iniciar con ventana de login
    login = LoginView(abrir_main)
    login.run()

if __name__ == "__main__":
    main()