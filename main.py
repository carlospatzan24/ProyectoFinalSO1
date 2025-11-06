from controllers.controlador import Controlador
from views.interfaz import Interfaz
from views.login import LoginWindow

def main():
    print("=" * 60)
    print("SISTEMA DE GESTIÓN DE PROCESOS Y RECURSOS")
    print("Algoritmo de Planificación: FCFS")
    print("=" * 60)
    
    while True:
        print("\nIniciando sistema de autenticación...")
        
        login = LoginWindow()
        usuario = login.ejecutar()
        
        if not usuario:
            print("\n👋 Sistema finalizado por el usuario")
            break
        
        print(f"\n✓ Usuario autenticado: {usuario}")
        print("Cargando procesos del sistema...")
        
        controlador = Controlador(usuario)
        
        print("Iniciando interfaz gráfica...")
        interfaz = Interfaz(controlador, usuario)
        interfaz.ejecutar()
        
        print(f"\n👤 Usuario {usuario} cerró sesión")
        print("Volviendo al sistema de autenticación...")
        
if __name__ == "__main__":
    main()