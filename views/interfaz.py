import tkinter as tk
from tkinter import ttk, messagebox
from utils.constantes import *
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

class Interfaz:
    
    def __init__(self, controlador, usuario):
        self.controlador = controlador
        self.usuario = usuario
        self.ventana = tk.Tk()
        self.ventana.title(f"Sistema de Gestión de Procesos - Usuario: {usuario}")
        self.ventana.geometry(f"{ANCHO_VENTANA}x{ALTO_VENTANA}")
        self.ventana.configure(bg=COLOR_FONDO)
        
        self.actualizar_activo = False
        
        self.datos_cpu = []
        self.datos_memoria = []
        self.tiempos = []
        self.contador_tiempo = 0
        
        self.label_memoria = None
        self.label_activos = None
        self.label_nuevos = None
        self.label_listos = None
        self.label_ejecucion = None
        self.label_bloqueados = None
        

        self.proceso_seleccionado = None
        
        self.configurar_estilo()
        self.crear_interfaz()

        self.crear_menu_contextual()
        self.iniciar_actualizacion()
        
    def configurar_estilo(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TNotebook', background=COLOR_FONDO)
        style.configure('TNotebook.Tab', 
                       font=('Arial', 10, 'bold'),
                       padding=[20, 10])
        style.map('TNotebook.Tab',
                 background=[('selected', COLOR_SECUNDARIO)],
                 foreground=[('selected', COLOR_TEXTO_CLARO)])
        
        style.configure('TFrame', background=COLOR_FONDO)
        style.configure('TLabel', background=COLOR_FONDO, font=('Arial', 9))
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), foreground=COLOR_PRIMARIO)
        
        style.configure('TButton', font=('Arial', 9, 'bold'), padding=6)
        style.configure('Accent.TButton', font=('Arial', 10, 'bold'))
        
    def crear_menu_contextual(self):

        self.menu_contextual = tk.Menu(self.ventana, tearoff=0, bg='white', fg=COLOR_TEXTO)
        self.menu_contextual.add_command(
            label="🛑 Finalizar Proceso", 
            command=self.finalizar_proceso_seleccionado,
            font=("Arial", 9)
        )
        
    def mostrar_menu_contextual(self, event):


        widget = event.widget
        item = widget.identify_row(event.y)
        
        if item:

            widget.selection_set(item)
            
            if widget == self.tree:
                self.proceso_seleccionado = self.obtener_proceso_de_tabla(item, self.tree)
            else:
                self.proceso_seleccionado = self.obtener_proceso_de_tabla(item, self.tree_terminados)
            
            self.menu_contextual.post(event.x_root, event.y_root)
    
    def obtener_proceso_de_tabla(self, item_id, tree):

        try:

            valores = tree.item(item_id, 'values')
            if valores:
                pid = int(valores[0]) 
                
                procesos = self.controlador.obtener_procesos()
                for proceso in procesos:
                    if proceso.pid == pid:
                        return proceso
                
                procesos_terminados = self.controlador.obtener_procesos_terminados()
                for proceso in procesos_terminados:
                    if proceso.pid == pid:
                        return proceso
                        
        except (ValueError, IndexError, AttributeError) as e:
            print(f"Error al obtener proceso de tabla: {e}")
        
        return None
    
    def finalizar_proceso_seleccionado(self):

        if not self.proceso_seleccionado:
            messagebox.showwarning("Advertencia", "No hay ningún proceso seleccionado")
            return
        
        try:
            pid = self.proceso_seleccionado.pid
            nombre = self.proceso_seleccionado.nombre
            estado = self.proceso_seleccionado.estado
            
            if estado == "Terminado":
                messagebox.showinfo(
                    "Información", 
                    f"El proceso ya está terminado:\n\nPID: {pid}\nNombre: {nombre}"
                )
                return
            
            respuesta = messagebox.askyesno(
                "Confirmar Finalización",
                f"¿Está seguro que desea finalizar el proceso?\n\n"
                f"PID: {pid}\n"
                f"Nombre: {nombre}\n"
                f"Estado: {estado}\n\n"
                f"Esta acción no se puede deshacer."
            )
            
            if respuesta:
                exito, mensaje = self.controlador.terminar_proceso(pid)
                
                if exito:
                    messagebox.showinfo("✓ Éxito", mensaje)

                    self.actualizar_tabla()
                    self.actualizar_tabla_terminados()
                    self.actualizar_estadisticas()
                else:
                    messagebox.showerror("✗ Error", mensaje)
                    
        except Exception as e:
            messagebox.showerror("Error", f"Error al finalizar proceso: {str(e)}")
        
        finally:

            self.proceso_seleccionado = None
        
    def crear_interfaz(self):
        main_frame = ttk.Frame(self.ventana, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.ventana.columnconfigure(0, weight=1)
        self.ventana.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        self.crear_header(main_frame)
        
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        self.crear_pestana_procesos()
        self.crear_pestana_terminados()
        self.crear_pestana_graficas()
        
    def crear_header(self, parent):
        header_frame = tk.Frame(parent, bg=COLOR_PRIMARIO, height=80)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        header_frame.grid_propagate(False)
        
        content_frame = tk.Frame(header_frame, bg=COLOR_PRIMARIO)
        content_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        left_frame = tk.Frame(content_frame, bg=COLOR_PRIMARIO)
        left_frame.pack(side='left', fill='y')
        
        title_label = tk.Label(left_frame, 
                              text="Sistema de Gestión de Procesos",
                              font=("Arial", 16, "bold"),
                              bg=COLOR_PRIMARIO,
                              fg=COLOR_TEXTO_CLARO)
        title_label.pack(anchor='w')
        
        user_label = tk.Label(left_frame,
                             text=f"👤 Usuario: {self.usuario}  |  Algoritmo: FCFS",
                             font=("Arial", 10),
                             bg=COLOR_PRIMARIO,
                             fg=COLOR_SECUNDARIO)
        user_label.pack(anchor='w', pady=(5, 0))
        
        right_frame = tk.Frame(content_frame, bg=COLOR_PRIMARIO)
        right_frame.pack(side='right', fill='y')
        
        self.label_estado = tk.Label(right_frame,
                                     text="● DETENIDO",
                                     font=("Arial", 11, "bold"),
                                     bg=COLOR_PRIMARIO,
                                     fg=COLOR_PELIGRO)
        self.label_estado.pack(pady=(0, 5))
        
        btn_frame = tk.Frame(right_frame, bg=COLOR_PRIMARIO)
        btn_frame.pack()
        
        self.btn_iniciar = tk.Button(btn_frame,
                                     text="▶ INICIAR",
                                     font=("Arial", 9, "bold"),
                                     bg=COLOR_EXITO,
                                     fg=COLOR_TEXTO_CLARO,
                                     relief='flat',
                                     cursor='hand2',
                                     padx=15,
                                     pady=5,
                                     command=self.iniciar_planificador)
        self.btn_iniciar.pack(side='left', padx=5)
        
        self.btn_detener = tk.Button(btn_frame,
                                     text="⏹ DETENER",
                                     font=("Arial", 9, "bold"),
                                     bg=COLOR_PELIGRO,
                                     fg=COLOR_TEXTO_CLARO,
                                     relief='flat',
                                     cursor='hand2',
                                     padx=15,
                                     pady=5,
                                     state='disabled',
                                     command=self.detener_planificador)
        self.btn_detener.pack(side='left', padx=5)
        
        self.btn_salir = tk.Button(btn_frame,
                                   text="🚪 SALIR",
                                   font=("Arial", 9, "bold"),
                                   bg=COLOR_ADVERTENCIA,
                                   fg=COLOR_TEXTO_CLARO,
                                   relief='flat',
                                   cursor='hand2',
                                   padx=15,
                                   pady=5,
                                   command=self.salir_a_login)
        self.btn_salir.pack(side='left', padx=5)
        
    def crear_pestana_procesos(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  📊 Procesos del Sistema  ")
        
        self.crear_panel_controles(tab)
        
        self.crear_panel_estadisticas(tab)
        
        self.crear_tabla_procesos(tab, es_terminados=False)
        
    def crear_pestana_terminados(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  ✓ Procesos Terminados  ")
        
        title_frame = tk.Frame(tab, bg=COLOR_FONDO)
        title_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(title_frame,
                text="Historial de Procesos Completados",
                font=("Arial", 14, "bold"),
                bg=COLOR_FONDO,
                fg=COLOR_PRIMARIO).pack(anchor='w')
        
        self.crear_tabla_procesos(tab, es_terminados=True)
        
        btn_frame = tk.Frame(tab, bg=COLOR_FONDO)
        btn_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Button(btn_frame,
                 text="🗑 Limpiar Historial",
                 font=("Arial", 10, "bold"),
                 bg=COLOR_PELIGRO,
                 fg=COLOR_TEXTO_CLARO,
                 relief='flat',
                 cursor='hand2',
                 padx=20,
                 pady=8,
                 command=self.limpiar_terminados).pack(side='left', padx=5)
        
        tk.Button(btn_frame,
                 text="🔄 Actualizar",
                 font=("Arial", 10, "bold"),
                 bg=COLOR_SECUNDARIO,
                 fg=COLOR_TEXTO_CLARO,
                 relief='flat',
                 cursor='hand2',
                 padx=20,
                 pady=8,
                 command=self.actualizar_tabla_terminados).pack(side='left', padx=5)
        
    def crear_pestana_graficas(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  📈 Gráficas de Rendimiento  ")
        
        title_frame = tk.Frame(tab, bg=COLOR_FONDO)
        title_frame.pack(fill='x', padx=20, pady=10)
        
        tk.Label(title_frame,
                text="Monitoreo de Recursos en Tiempo Real",
                font=("Arial", 14, "bold"),
                bg=COLOR_FONDO,
                fg=COLOR_PRIMARIO).pack(anchor='w')
        
        graficas_frame = tk.Frame(tab, bg=COLOR_FONDO)
        graficas_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.fig = Figure(figsize=(12, 6), facecolor=COLOR_FONDO)
        
        self.ax_cpu = self.fig.add_subplot(2, 1, 1)
        self.ax_cpu.set_title('Uso de CPU (%)', fontsize=12, fontweight='bold', color=COLOR_PRIMARIO)
        self.ax_cpu.set_ylabel('Porcentaje', fontsize=10)
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.grid(True, alpha=0.3)
        self.ax_cpu.set_facecolor('#FFFFFF')
        
        self.ax_memoria = self.fig.add_subplot(2, 1, 2)
        self.ax_memoria.set_title('Uso de Memoria (%)', fontsize=12, fontweight='bold', color=COLOR_PRIMARIO)
        self.ax_memoria.set_xlabel('Tiempo (s)', fontsize=10)
        self.ax_memoria.set_ylabel('Porcentaje', fontsize=10)
        self.ax_memoria.set_ylim(0, 100)
        self.ax_memoria.grid(True, alpha=0.3)
        self.ax_memoria.set_facecolor('#FFFFFF')
        
        self.fig.tight_layout(pad=3.0)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=graficas_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
    def crear_panel_controles(self, parent):
        control_frame = tk.LabelFrame(parent,
                                     text=" Crear Nuevo Proceso ",
                                     font=("Arial", 11, "bold"),
                                     bg=COLOR_FONDO,
                                     fg=COLOR_PRIMARIO,
                                     relief='solid',
                                     bd=1)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        inner_frame = tk.Frame(control_frame, bg=COLOR_FONDO)
        inner_frame.pack(fill='x', padx=15, pady=15)
        
        row1 = tk.Frame(inner_frame, bg=COLOR_FONDO)
        row1.pack(fill='x', pady=5)
        
        tk.Label(row1, text="Nombre del Proceso:", font=("Arial", 10), 
                bg=COLOR_FONDO).pack(side='left', padx=(0, 10))
        self.entry_nombre = tk.Entry(row1, font=("Arial", 10), width=20, relief='solid', bd=1)
        self.entry_nombre.pack(side='left', padx=5)
        
        tk.Label(row1, text="Memoria (MB):", font=("Arial", 10),
                bg=COLOR_FONDO).pack(side='left', padx=(20, 10))
        self.entry_memoria = tk.Entry(row1, font=("Arial", 10), width=12, relief='solid', bd=1)
        self.entry_memoria.pack(side='left', padx=5)
        
        tk.Label(row1, text="Tiempo CPU (ms):", font=("Arial", 10),
                bg=COLOR_FONDO).pack(side='left', padx=(20, 10))
        self.entry_tiempo = tk.Entry(row1, font=("Arial", 10), width=12, relief='solid', bd=1)
        self.entry_tiempo.pack(side='left', padx=5)
        
        tk.Label(row1, text="Prioridad:", font=("Arial", 10),
                bg=COLOR_FONDO).pack(side='left', padx=(20, 10))
        self.entry_prioridad = tk.Entry(row1, font=("Arial", 10), width=8, relief='solid', bd=1)
        self.entry_prioridad.insert(0, "1")
        self.entry_prioridad.pack(side='left', padx=5)
        
        tk.Button(row1,
                 text="➕ CREAR PROCESO",
                 font=("Arial", 10, "bold"),
                 bg=COLOR_INFO,
                 fg=COLOR_TEXTO_CLARO,
                 relief='flat',
                 cursor='hand2',
                 padx=20,
                 pady=8,
                 command=self.crear_proceso).pack(side='left', padx=20)
        
    def crear_panel_estadisticas(self, parent):
        stats_frame = tk.Frame(parent, bg=COLOR_FONDO)
        stats_frame.pack(fill='x', padx=20, pady=10)
        
        stats = [
            ("Memoria", "memoria", COLOR_SECUNDARIO),
            ("Procesos Activos", "activos", COLOR_INFO),
            ("Nuevos", "nuevos", COLOR_NUEVO),
            ("Listos", "listos", COLOR_LISTO),
            ("En Ejecución", "ejecucion", COLOR_EJECUCION),
            ("Bloqueados", "bloqueados", COLOR_BLOQUEADO)
        ]
        
        for i, (titulo, key, color) in enumerate(stats):
            card = tk.Frame(stats_frame, bg='white', relief='solid', bd=1)
            card.grid(row=0, column=i, padx=5, sticky='ew')
            stats_frame.columnconfigure(i, weight=1)
            
            tk.Label(card, text=titulo, font=("Arial", 9), bg='white',
                    fg=COLOR_TEXTO).pack(pady=(10, 5))
            
            label = tk.Label(card, text="0", font=("Arial", 20, "bold"),
                           bg='white', fg=color)
            label.pack(pady=(0, 10))
            
            setattr(self, f"label_{key}", label)
        
    def crear_tabla_procesos(self, parent, es_terminados=False):
        table_frame = tk.Frame(parent, bg=COLOR_FONDO)
        table_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        hsb = ttk.Scrollbar(table_frame, orient="horizontal")
        
        if es_terminados:
            columnas = ('PID', 'Nombre', 'Usuario', 'Memoria', 'Tiempo CPU Total',
                       'Tiempo Ejecutado', 'Tiempo Ejecución Real', 'Prioridad')
        else:
            columnas = ('PID', 'Nombre', 'Estado', 'Usuario', 'Memoria', 'CPU %',
                       'Tiempo CPU', 'Tiempo Restante', 'Prioridad')
        
        tree = ttk.Treeview(table_frame, columns=columnas, show='headings',
                          yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=15)
        
        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)
        
        anchos = [80, 180, 120, 120, 100, 100, 120, 140, 80] if not es_terminados else [80, 180, 120, 100, 140, 140, 180, 80]
        
        for col, ancho in zip(columnas, anchos):
            tree.heading(col, text=col)
            tree.column(col, width=ancho, anchor='center')
        
        tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        
        tree.tag_configure('Nuevo', background='#E3F2FD')
        tree.tag_configure('Listo', background='#FFF3E0')
        tree.tag_configure('En Ejecución', background='#E8F5E9')
        tree.tag_configure('Bloqueado', background='#FFEBEE')
        tree.tag_configure('Terminado', background='#F5F5F5')
        

        tree.bind("<Button-3>", self.mostrar_menu_contextual)
        
 
        def on_enter(event):
            event.widget.configure(cursor="hand2")
        
        def on_leave(event):
            event.widget.configure(cursor="")
        
        tree.bind("<Enter>", on_enter)
        tree.bind("<Leave>", on_leave)
        
        if not es_terminados:
            self.tree = tree
        else:
            self.tree_terminados = tree
    
    def crear_proceso(self):
        nombre = self.entry_nombre.get()
        memoria = self.entry_memoria.get()
        tiempo = self.entry_tiempo.get()
        prioridad = self.entry_prioridad.get()
        
        exito, mensaje = self.controlador.crear_proceso(nombre, memoria, tiempo, prioridad)
        
        if exito:
            messagebox.showinfo("✓ Éxito", mensaje)
            self.entry_nombre.delete(0, tk.END)
            self.entry_memoria.delete(0, tk.END)
            self.entry_tiempo.delete(0, tk.END)
            self.entry_prioridad.delete(0, tk.END)
            self.entry_prioridad.insert(0, "1")
            self.actualizar_tabla()
        else:
            messagebox.showerror("✗ Error", mensaje)
    
    def iniciar_planificador(self):
        exito, mensaje = self.controlador.iniciar_planificador()
        
        if exito:
            self.btn_iniciar.config(state='disabled')
            self.btn_detener.config(state='normal')
            self.label_estado.config(text="● EJECUTANDO", fg=COLOR_EXITO)
            messagebox.showinfo("✓ Éxito", mensaje)
        else:
            messagebox.showwarning("⚠ Advertencia", mensaje)
    
    def detener_planificador(self):
        exito, mensaje = self.controlador.detener_planificador()
        
        if exito:
            self.btn_iniciar.config(state='normal')
            self.btn_detener.config(state='disabled')
            self.label_estado.config(text="● DETENIDO", fg=COLOR_PELIGRO)
            messagebox.showinfo("✓ Éxito", mensaje)
        else:
            messagebox.showwarning("⚠ Advertencia", mensaje)
    
    def salir_a_login(self):
        if self.controlador.esta_ejecutando():
            respuesta = messagebox.askyesno(
                "Confirmar salida",
                "El planificador está en ejecución. ¿Desea salir al login?"
            )
            
            if respuesta:
                self.controlador.detener_planificador()
                self.actualizar_activo = False
                self.ventana.quit()
        else:
            respuesta = messagebox.askyesno(
                "Confirmar salida",
                "¿Desea salir al login?"
            )
            
            if respuesta:
                self.actualizar_activo = False
                self.ventana.quit()
    
    def limpiar_terminados(self):
        respuesta = messagebox.askyesno("Confirmar", 
                                        "¿Eliminar todos los procesos terminados del historial?")
        if respuesta:
            exito, mensaje = self.controlador.limpiar_terminados()
            if exito:
                messagebox.showinfo("✓ Éxito", mensaje)
                self.actualizar_tabla_terminados()
    
    def actualizar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        procesos = self.controlador.obtener_procesos()
        
        for proceso in procesos:
            info = proceso.obtener_info()
            valores = (
                info['pid'],
                info['nombre'],
                info['estado'],
                info['usuario'],
                info['memoria'],
                info['cpu'],
                info['tiempo_cpu'],
                info['tiempo_restante'],
                info['prioridad']
            )
            
            self.tree.insert('', 'end', values=valores, tags=(info['estado'],))
        
        self.actualizar_estadisticas()
    
    def actualizar_tabla_terminados(self):
        try:
            for item in self.tree_terminados.get_children():
                self.tree_terminados.delete(item)
            
            procesos = self.controlador.obtener_procesos_terminados()
            
            for proceso in procesos:
                try:
                    info = proceso.obtener_info()
                    valores = (
                        info.get('pid', 'N/A'),
                        info.get('nombre', 'N/A'),
                        info.get('usuario', 'N/A'),
                        info.get('memoria', '0 MB'),
                        info.get('tiempo_cpu', '0 ms'),
                        info.get('tiempo_ejecutado', '0 ms'),
                        info.get('tiempo_ejecucion_total', '0.00 s'),
                        info.get('prioridad', 1)
                    )
                    
                    self.tree_terminados.insert('', 'end', values=valores, tags=('Terminado',))
                except Exception as e:
                    print(f"Error al agregar proceso terminado a tabla: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error al actualizar tabla de terminados: {e}")
    
    def actualizar_estadisticas(self):
        stats = self.controlador.obtener_estadisticas()
        
        self.label_memoria.config(
            text=f"{stats['memoria_usada']}/{stats['memoria_total']} MB\n({stats['uso_memoria_porcentaje']:.1f}%)"
        )
        self.label_activos.config(text=str(stats['procesos_activos']))
        self.label_nuevos.config(text=str(stats['procesos_nuevos']))
        self.label_listos.config(text=str(stats['procesos_listos']))
        self.label_ejecucion.config(text=str(stats['procesos_ejecucion']))
        self.label_bloqueados.config(text=str(stats['procesos_bloqueados']))
    
    def actualizar_graficas(self):
        stats = self.controlador.obtener_estadisticas()
        
        self.contador_tiempo += 1
        self.tiempos.append(self.contador_tiempo)
        self.datos_cpu.append(stats['uso_cpu_porcentaje'])
        self.datos_memoria.append(stats['uso_memoria_porcentaje'])
        
        if len(self.tiempos) > 60:
            self.tiempos.pop(0)
            self.datos_cpu.pop(0)
            self.datos_memoria.pop(0)
        
        self.ax_cpu.clear()
        self.ax_memoria.clear()
        
        self.ax_cpu.plot(self.tiempos, self.datos_cpu, color=COLOR_EXITO, linewidth=2, marker='o', markersize=4)
        self.ax_cpu.fill_between(self.tiempos, self.datos_cpu, alpha=0.3, color=COLOR_EXITO)
        self.ax_cpu.set_title('Uso de CPU (%)', fontsize=12, fontweight='bold', color=COLOR_PRIMARIO)
        self.ax_cpu.set_ylabel('Porcentaje', fontsize=10)
        self.ax_cpu.set_ylim(0, 100)
        self.ax_cpu.grid(True, alpha=0.3)
        self.ax_cpu.set_facecolor('#FFFFFF')
        
        self.ax_memoria.plot(self.tiempos, self.datos_memoria, color=COLOR_SECUNDARIO, linewidth=2, marker='s', markersize=4)
        self.ax_memoria.fill_between(self.tiempos, self.datos_memoria, alpha=0.3, color=COLOR_SECUNDARIO)
        self.ax_memoria.set_title('Uso de Memoria (%)', fontsize=12, fontweight='bold', color=COLOR_PRIMARIO)
        self.ax_memoria.set_xlabel('Tiempo (s)', fontsize=10)
        self.ax_memoria.set_ylabel('Porcentaje', fontsize=10)
        self.ax_memoria.set_ylim(0, 100)
        self.ax_memoria.grid(True, alpha=0.3)
        self.ax_memoria.set_facecolor('#FFFFFF')
        
        self.fig.tight_layout(pad=3.0)
        self.canvas.draw()
    
    def iniciar_actualizacion(self):
        self.actualizar_activo = True
        self.actualizar_periodicamente()
    
    def actualizar_periodicamente(self):
        if self.actualizar_activo:
            self.actualizar_tabla()
            self.actualizar_tabla_terminados()
            self.actualizar_graficas()
            self.ventana.after(1000, self.actualizar_periodicamente)
    
    def ejecutar(self):
        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)
        self.ventana.mainloop()
        self.ventana.destroy()
    
    def cerrar_aplicacion(self):
        if self.controlador.esta_ejecutando():
            respuesta = messagebox.askyesno(
                "Confirmar salida",
                "El planificador está en ejecución. ¿Desea salir?"
            )
            
            if respuesta:
                self.controlador.detener_planificador()
                self.actualizar_activo = False
                self.ventana.destroy()
        else:
            self.actualizar_activo = False
            self.ventana.destroy()