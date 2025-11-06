import threading
import time
from collections import deque
from utils.constantes import *
from models.proceso import Proceso

class GestorProcesos:
    
    def __init__(self, usuario_actual="USUARIO"):
        self.cola_nuevos = deque()
        self.cola_listos = deque()
        self.proceso_ejecucion = None
        self.cola_bloqueados = deque()
        self.procesos_terminados = []
        
        self.todos_procesos = []
        
        self.memoria_disponible = MEMORIA_TOTAL
        self.memoria_usada = 0
        
        self.usuario_actual = usuario_actual
        
        self.ejecutando = False
        self.hilo_scheduler = None
        self.lock = threading.Lock()
        
        self.total_procesos_creados = 0
        self.total_procesos_terminados = 0
        
    def crear_proceso(self, nombre, memoria, tiempo_cpu, prioridad=1):
        with self.lock:
            if memoria > MEMORIA_TOTAL:
                return None, f"Memoria solicitada ({memoria} MB) excede el total del sistema ({MEMORIA_TOTAL} MB)"
            
            proceso = Proceso(nombre, memoria, tiempo_cpu, prioridad, self.usuario_actual)
            
            self.cola_nuevos.append(proceso)  
            self.todos_procesos.append(proceso)
            self.total_procesos_creados += 1
            
            print(f"✓ Proceso creado: PID={proceso.pid}, Nombre={nombre}, Memoria={memoria}MB, Tiempo={tiempo_cpu}ms")
            
            return proceso, "Proceso creado exitosamente"
    
    def admitir_procesos(self):
        with self.lock:
    
            procesos_admitidos = []
            
       
            procesos_por_admitir = list(self.cola_nuevos)  
            
            for proceso in procesos_por_admitir:
                if proceso.memoria_requerida <= self.memoria_disponible:
                    
                    self.memoria_disponible -= proceso.memoria_requerida
                    self.memoria_usada += proceso.memoria_requerida
                    proceso.asignar_memoria(proceso.memoria_requerida)
                    
                    
                    proceso.cambiar_estado(ESTADO_LISTO)
                    self.cola_listos.append(proceso) 
                    procesos_admitidos.append(proceso)
                    
                    print(f"→ Proceso PID={proceso.pid} admitido a cola de listos (Orden: {len(self.cola_listos)})")
            
           
            for proceso in procesos_admitidos:
                if proceso in self.cola_nuevos:
                    self.cola_nuevos.remove(proceso)
    
    def planificar_fcfs(self):
        with self.lock:

            if self.proceso_ejecucion is None and len(self.cola_listos) > 0:

                self.proceso_ejecucion = self.cola_listos.popleft()
                self.proceso_ejecucion.cambiar_estado(ESTADO_EJECUCION)
                print(f"▶ Ejecutando proceso PID={self.proceso_ejecucion.pid}, "
                      f"Nombre={self.proceso_ejecucion.nombre}, "
                      f"Tiempo={self.proceso_ejecucion.tiempo_cpu}ms "
                      f"(Orden en cola: PRIMERO)")
    
    def ejecutar_proceso(self):
        if self.proceso_ejecucion is None:
            return
        
        with self.lock:
            proceso = self.proceso_ejecucion
            

            terminado = proceso.ejecutar(QUANTUM_TIME)
            
            if terminado:

                print(f"✓ Proceso PID={proceso.pid} TERMINADO "
                      f"(ejecutó {proceso.tiempo_cpu}ms, "
                      f"tiempo real: {proceso.tiempo_ejecutado:.0f}ms)")
                
                self.procesos_terminados.append(proceso)
                self.total_procesos_terminados += 1
                
  
                self.memoria_disponible += proceso.memoria_asignada
                self.memoria_usada -= proceso.memoria_asignada
                proceso.liberar_memoria()
                
                self.proceso_ejecucion = None
    
    def scheduler_loop(self):
        print("🚀 Scheduler iniciado - Modo FCFS PURO (First-Come, First-Served)")
        print("📋 Orden de ejecución: Por orden de creación (PID más bajo primero)")
        
        while self.ejecutando:
  
            self.admitir_procesos()
            

            self.planificar_fcfs()
            

            self.ejecutar_proceso()
            
            time.sleep(0.1) 
        
        print("⏹ Scheduler detenido")
    
    def iniciar_scheduler(self):
        if not self.ejecutando:
            self.ejecutando = True
            self.hilo_scheduler = threading.Thread(target=self.scheduler_loop, daemon=True)
            self.hilo_scheduler.start()
            return True, "Planificador iniciado"
        return False, "El planificador ya está ejecutándose"
    
    def detener_scheduler(self):
        if self.ejecutando:
            self.ejecutando = False
            if self.hilo_scheduler:
                self.hilo_scheduler.join(timeout=2)
            return True, "Planificador detenido"
        return False, "El planificador no está ejecutándose"
    
    def terminar_proceso(self, pid):
        with self.lock:

            if self.proceso_ejecucion and self.proceso_ejecucion.pid == pid:
                proceso = self.proceso_ejecucion
                proceso.tiempo_fin = time.time()
                proceso.cambiar_estado(ESTADO_TERMINADO)
                self.procesos_terminados.append(proceso)
                self.total_procesos_terminados += 1
                
                self.memoria_disponible += proceso.memoria_asignada
                self.memoria_usada -= proceso.memoria_asignada
                proceso.liberar_memoria()
                
                self.proceso_ejecucion = None
                print(f"✗ Proceso PID={pid} terminado manualmente")
                return True, "Proceso terminado"
            

            for proceso in list(self.cola_listos):
                if proceso.pid == pid:
                    self.cola_listos.remove(proceso)
                    proceso.tiempo_fin = time.time()
                    proceso.cambiar_estado(ESTADO_TERMINADO)
                    self.procesos_terminados.append(proceso)
                    self.total_procesos_terminados += 1
                    
                    self.memoria_disponible += proceso.memoria_asignada
                    self.memoria_usada -= proceso.memoria_asignada
                    proceso.liberar_memoria()
                    
                    print(f"✗ Proceso PID={pid} terminado manualmente")
                    return True, "Proceso terminado"
            

            for proceso in list(self.cola_bloqueados):
                if proceso.pid == pid:
                    self.cola_bloqueados.remove(proceso)
                    proceso.tiempo_fin = time.time()
                    proceso.cambiar_estado(ESTADO_TERMINADO)
                    self.procesos_terminados.append(proceso)
                    self.total_procesos_terminados += 1
                    
                    self.memoria_disponible += proceso.memoria_asignada
                    self.memoria_usada -= proceso.memoria_asignada
                    proceso.liberar_memoria()
                    
                    print(f"✗ Proceso PID={pid} terminado manualmente")
                    return True, "Proceso terminado"
            
            for proceso in list(self.cola_nuevos):
                if proceso.pid == pid:
                    self.cola_nuevos.remove(proceso)
                    proceso.cambiar_estado(ESTADO_TERMINADO)
                    self.procesos_terminados.append(proceso)
                    self.total_procesos_terminados += 1
                    print(f"✗ Proceso PID={pid} terminado manualmente")
                    return True, "Proceso terminado"
            
            return False, "Proceso no encontrado"
    
    def obtener_todos_procesos(self):
        with self.lock:
            procesos = []

            procesos.extend(list(self.cola_nuevos))
            procesos.extend(list(self.cola_listos))
            if self.proceso_ejecucion:
                procesos.append(self.proceso_ejecucion)
            procesos.extend(list(self.cola_bloqueados))
            return procesos
    
    def obtener_estadisticas(self):
        with self.lock:
            total_activos = (len(self.cola_nuevos) + len(self.cola_listos) + 
                           (1 if self.proceso_ejecucion else 0) + len(self.cola_bloqueados))
            
            uso_memoria_porcentaje = (self.memoria_usada / MEMORIA_TOTAL) * 100
            
            uso_cpu_porcentaje = 0.0
            if self.proceso_ejecucion:
                uso_cpu_porcentaje = self.proceso_ejecucion.uso_cpu
            
            return {
                'memoria_total': MEMORIA_TOTAL,
                'memoria_usada': self.memoria_usada,
                'memoria_disponible': self.memoria_disponible,
                'uso_memoria_porcentaje': uso_memoria_porcentaje,
                'uso_cpu_porcentaje': uso_cpu_porcentaje,
                'procesos_activos': total_activos,
                'procesos_nuevos': len(self.cola_nuevos),
                'procesos_listos': len(self.cola_listos),
                'procesos_ejecucion': 1 if self.proceso_ejecucion else 0,
                'procesos_bloqueados': len(self.cola_bloqueados),
                'procesos_terminados': len(self.procesos_terminados),
                'total_creados': self.total_procesos_creados
            }
    
    def limpiar_terminados(self):
        with self.lock:
            cantidad = len(self.procesos_terminados)
            self.procesos_terminados.clear()
            print(f"🗑 {cantidad} procesos terminados eliminados del historial")
            return cantidad