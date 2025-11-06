from models.gestor_procesos import GestorProcesos

class Controlador:
    
    def __init__(self, usuario="USUARIO"):

        self.gestor = GestorProcesos(usuario_actual=usuario)
        self.scheduler_activo = False
        self.usuario_actual = usuario
        
    def crear_proceso(self, nombre, memoria, tiempo_cpu, prioridad):

        try:
            memoria = int(memoria)
            tiempo_cpu = int(tiempo_cpu)
            prioridad = int(prioridad)
            
            if memoria <= 0 or tiempo_cpu <= 0:
                return False, "Los valores deben ser positivos"
            
            if not nombre.strip():
                return False, "El nombre no puede estar vacío"
            
            proceso, mensaje = self.gestor.crear_proceso(
                nombre.strip(), 
                memoria, 
                tiempo_cpu, 
                prioridad
            )
            
            if proceso:
                return True, f"Proceso creado: PID {proceso.pid}"
            else:
                return False, mensaje
                
        except ValueError:
            return False, "Los valores de memoria, tiempo y prioridad deben ser números"
        except Exception as e:
            return False, f"Error al crear proceso: {str(e)}"
    
    def iniciar_planificador(self):
        exito, mensaje = self.gestor.iniciar_scheduler()
        if exito:
            self.scheduler_activo = True
        return exito, mensaje
    
    def detener_planificador(self):
        exito, mensaje = self.gestor.detener_scheduler()
        if exito:
            self.scheduler_activo = False
        return exito, mensaje
    
    def terminar_proceso(self, pid):
        try:
            pid = int(pid)
            return self.gestor.terminar_proceso(pid)
        except ValueError:
            return False, "PID inválido"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def obtener_procesos(self):
        return self.gestor.obtener_todos_procesos()
    
    def obtener_procesos_terminados(self):
        return self.gestor.procesos_terminados
    
    def obtener_estadisticas(self):
        return self.gestor.obtener_estadisticas()
    
    def limpiar_terminados(self):
        cantidad = self.gestor.limpiar_terminados()
        return True, f"{cantidad} procesos terminados eliminados"
    
    def esta_ejecutando(self):
        return self.scheduler_activo