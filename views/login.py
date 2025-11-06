import tkinter as tk
from tkinter import ttk, messagebox
from utils.constantes import *

class LoginWindow:
    
    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Sistema de Gestión de Procesos - Inicio de Sesión")
        self.ventana.geometry("500x700")
        self.ventana.configure(bg=COLOR_PRIMARIO)
        self.ventana.resizable(False, False)
        
        self.usuario_autenticado = None
        self.crear_interfaz()
        
    def crear_interfaz(self):

        main_frame = tk.Frame(self.ventana, bg=COLOR_PRIMARIO)
        main_frame.pack(expand=True, fill='both', padx=40, pady=40)
        

        title_label = tk.Label(
            main_frame,
            text="      🖥️",
            font=("Arial", 72),
            bg=COLOR_PRIMARIO,
            fg=COLOR_TEXTO_CLARO
        )
        title_label.pack(pady=(0, 10), anchor="w")
        
        
        title_text = tk.Label(
            main_frame,
            text="Sistema de Gestión\nde Procesos",
            font=("Arial", 24, "bold"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_TEXTO_CLARO,
            justify='center'
        )
        title_text.pack(pady=(0, 10))
        
        subtitle = tk.Label(
            main_frame,
            text="Algoritmo FCFS",
            font=("Arial", 12),
            bg=COLOR_PRIMARIO,
            fg=COLOR_SECUNDARIO
        )
        subtitle.pack(pady=(0, 40))

        login_frame = tk.Frame(main_frame, bg=COLOR_TEXTO_CLARO, relief='raised', bd=2)
        login_frame.pack(fill='x', padx=20)
        

        inner_frame = tk.Frame(login_frame, bg=COLOR_TEXTO_CLARO)
        inner_frame.pack(padx=30, pady=30, fill='both')
        
        user_label = tk.Label(
            inner_frame,
            text="Usuario:",
            font=("Arial", 12, "bold"),
            bg=COLOR_TEXTO_CLARO,
            fg=COLOR_TEXTO
        )
        user_label.pack(anchor='w', pady=(0, 5))
        
        self.combo_usuario = ttk.Combobox(
            inner_frame,
            values=list(USUARIOS.keys()),
            font=("Arial", 11),
            state='readonly'
        )
        self.combo_usuario.pack(fill='x', pady=(0, 20))
        if len(USUARIOS) > 0:
            self.combo_usuario.current(0)
        
        pass_label = tk.Label(
            inner_frame,
            text="Contraseña:",
            font=("Arial", 12, "bold"),
            bg=COLOR_TEXTO_CLARO,
            fg=COLOR_TEXTO
        )
        pass_label.pack(anchor='w', pady=(0, 5))
        
        self.entry_password = tk.Entry(
            inner_frame,
            font=("Arial", 11),
            show="●",
            relief='solid',
            bd=1
        )
        self.entry_password.pack(fill='x', pady=(0, 25))
        self.entry_password.bind('<Return>', lambda e: self.iniciar_sesion())
        
        btn_login = tk.Button(
            inner_frame,
            text="INICIAR SESIÓN",
            font=("Arial", 12, "bold"),
            bg=COLOR_EXITO,
            fg=COLOR_TEXTO_CLARO,
            relief='flat',
            cursor='hand2',
            command=self.iniciar_sesion,
            height=2
        )
        btn_login.pack(fill='x')
        
        btn_login.bind('<Enter>', lambda e: btn_login.config(bg="#229954"))
        btn_login.bind('<Leave>', lambda e: btn_login.config(bg=COLOR_EXITO))
        
        btn_salir = tk.Button(
            inner_frame,
            text="🚪 SALIR DEL SISTEMA",
            font=("Arial", 10, "bold"),
            bg=COLOR_ADVERTENCIA,
            fg=COLOR_TEXTO_CLARO,
            relief='flat',
            cursor='hand2',
            command=self.salir_sistema,
            pady=8
        )
        btn_salir.pack(fill='x', pady=(10, 0))
        
        info_frame = tk.Frame(main_frame, bg=COLOR_PRIMARIO)
        info_frame.pack(pady=(30, 0))
        
        info_label = tk.Label(
            info_frame,
            font=("Arial", 9, "italic"),
            bg=COLOR_PRIMARIO,
            fg=COLOR_TEXTO_CLARO
        )
        info_label.pack()
        
        for usuario, password in USUARIOS.items():
            user_info = tk.Label(
                info_frame,
                text=f"• {usuario}: {password}",
                font=("Arial", 8),
                bg=COLOR_PRIMARIO,
                fg=COLOR_SECUNDARIO
            )
            user_info.pack()
    
    def iniciar_sesion(self):
        usuario = self.combo_usuario.get()
        password = self.entry_password.get()
        
        if not usuario:
            messagebox.showerror("Error", "Seleccione un usuario")
            return
        
        if not password:
            messagebox.showerror("Error", "Ingrese la contraseña")
            return
        
        if usuario in USUARIOS and USUARIOS[usuario] == password:
            self.usuario_autenticado = usuario
            self.ventana.destroy()
        else:
            messagebox.showerror(
                "Error de Autenticación",
                "Usuario o contraseña incorrectos.\nIntente nuevamente."
            )
            self.entry_password.delete(0, tk.END)
            self.entry_password.focus()
    
    def salir_sistema(self):
        respuesta = messagebox.askyesno(
            "Confirmar salida",
            "¿Está seguro que desea salir del sistema completamente?"
        )
        
        if respuesta:
            self.ventana.destroy()
    
    def ejecutar(self): 
        self.entry_password.focus()
        self.ventana.mainloop()
        return self.usuario_autenticado