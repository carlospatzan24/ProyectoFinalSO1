import time
import random
from utils.constantes import *

class Proceso:
    
    contador_pid = 1000  
    
    def __init__(self, nombre, memoria_requerida, tiempo_cpu, prioridad=1, usuario="USUARIO"):

        self.pid = Proceso.contador_pid
        Proceso.contador_pid += 1
        
        self.nombre = nombre
        self.memoria_requerida = memoria_requerida
        self.memoria_asignada = 0
        self.tiempo_cpu = tiempo_cpu  
        self.tiempo_restante = tiempo_cpu
        self.tiempo_ejecutado = 0
        self.prioridad = prioridad
        self.usuario = usuario
        
        self.estado = ESTADO_NUEVO
        self.tiempo_llegada = time.time()
        self.tiempo_inicio = None
        self.tiempo_fin = None
        

        self.tiempo_inicio_ejecucion = None
        
        self.uso_cpu = 0.0
        self.uso_memoria = 0.0
        self.io_read = 0.0
        self.io_write = 0.0
        
    def asignar_memoria(self, cantidad):
        self.memoria_asignada = cantidad
        self.uso_memoria = (self.memoria_asignada / MEMORIA_TOTAL) * 100
        
    def liberar_memoria(self):
        self.memoria_asignada = 0
        self.uso_memoria = 0.0
        
    def ejecutar(self, quantum):

        if self.estado != ESTADO_EJECUCION:
            return False
        
        if self.tiempo_inicio is None:
            self.tiempo_inicio = time.time()
            self.tiempo_inicio_ejecucion = time.time()
        
        tiempo_actual = time.time()
        tiempo_transcurrido_ms = (tiempo_actual - self.tiempo_inicio_ejecucion) * 1000
        
        self.tiempo_ejecutado = min(tiempo_transcurrido_ms, self.tiempo_cpu)
        self.tiempo_restante = max(0, self.tiempo_cpu - self.tiempo_ejecutado)
        
        self.uso_cpu = random.uniform(15, 85)
        
        if random.random() < 0.1:
            self.io_read = random.uniform(0.1, 5.0)
            self.io_write = random.uniform(0.1, 3.0)
        
        if self.tiempo_restante <= 0:
            self.tiempo_fin = time.time()
            self.cambiar_estado(ESTADO_TERMINADO)
            return True
            
        return False
        
    def cambiar_estado(self, nuevo_estado):
        self.estado = nuevo_estado
        
    def obtener_info(self):
        tiempo_ejecucion_total = 0
        if self.tiempo_inicio and self.tiempo_fin:
            tiempo_ejecucion_total = self.tiempo_fin - self.tiempo_inicio
        elif self.tiempo_inicio:
            tiempo_ejecucion_total = time.time() - self.tiempo_inicio
        
        return {
            'pid': self.pid,
            'nombre': self.nombre,
            'estado': self.estado,
            'memoria': f"{self.memoria_asignada} MB",
            'cpu': f"{self.uso_cpu:.1f}%",
            'tiempo_cpu': f"{self.tiempo_cpu} ms",
            'tiempo_restante': f"{self.tiempo_restante:.0f} ms",
            'tiempo_ejecutado': f"{self.tiempo_ejecutado:.0f} ms",  
            'tiempo_ejecucion_total': f"{tiempo_ejecucion_total:.2f} s",  
            'prioridad': self.prioridad,
            'usuario': self.usuario,
            'io_read': f"{self.io_read:.1f} MB/s",
            'io_write': f"{self.io_write:.1f} MB/s"
        }
        
    def __str__(self):
        return f"Proceso[PID={self.pid}, Nombre={self.nombre}, Estado={self.estado}]"
        
    def __repr__(self):
        return self.__str__()