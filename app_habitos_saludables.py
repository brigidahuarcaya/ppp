import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict

class AppHabitosSaludables:
    def __init__(self, root):
        self.root = root
        self.root.title("Control de Hábitos Saludables")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Datos
        self.habitos = []
        self.registros = defaultdict(list)
        self.archivo_datos = "habitos_data.json"
        
        # Cargar datos existentes
        self.cargar_datos()
        
        # Crear interfaz
        self.crear_interfaz()
        
        # Actualizar visualización
        self.actualizar_lista_habitos()
        self.actualizar_progreso()
    
    def crear_interfaz(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Título
        titulo = ttk.Label(main_frame, text="🏃‍♂️ Control de Hábitos Saludables", 
                          font=('Arial', 16, 'bold'))
        titulo.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Frame para agregar hábitos
        frame_agregar = ttk.LabelFrame(main_frame, text="Agregar Nuevo Hábito", padding="10")
        frame_agregar.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(frame_agregar, text="Nombre del hábito:").grid(row=0, column=0, sticky=tk.W)
        self.entry_habito = ttk.Entry(frame_agregar, width=30)
        self.entry_habito.grid(row=0, column=1, padx=(5, 10))
        
        ttk.Button(frame_agregar, text="Agregar", 
                  command=self.agregar_habito).grid(row=0, column=2)
        
        # Frame principal con dos columnas
        frame_principal = ttk.Frame(main_frame)
        frame_principal.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame_principal.columnconfigure(0, weight=1)
        frame_principal.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Lista de hábitos
        frame_habitos = ttk.LabelFrame(frame_principal, text="Mis Hábitos", padding="10")
        frame_habitos.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        frame_habitos.columnconfigure(0, weight=1)
        frame_habitos.rowconfigure(0, weight=1)
        
        # Treeview para mostrar hábitos
        columns = ('Hábito', 'Racha', 'Total')
        self.tree_habitos = ttk.Treeview(frame_habitos, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree_habitos.heading(col, text=col)
            self.tree_habitos.column(col, width=100)
        
        scrollbar_habitos = ttk.Scrollbar(frame_habitos, orient=tk.VERTICAL, command=self.tree_habitos.yview)
        self.tree_habitos.configure(yscrollcommand=scrollbar_habitos.set)
        
        self.tree_habitos.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_habitos.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Botones para hábitos
        frame_botones_habitos = ttk.Frame(frame_habitos)
        frame_botones_habitos.grid(row=1, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(frame_botones_habitos, text="✅ Completar", 
                  command=self.completar_habito).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(frame_botones_habitos, text="❌ Eliminar", 
                  command=self.eliminar_habito).pack(side=tk.LEFT, padx=(0, 5))
        
        # Frame de progreso
        frame_progreso = ttk.LabelFrame(frame_principal, text="Progreso Semanal", padding="10")
        frame_progreso.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        frame_progreso.columnconfigure(0, weight=1)
        frame_progreso.rowconfigure(0, weight=1)
        
        # Canvas para gráfico de progreso
        self.canvas_progreso = tk.Canvas(frame_progreso, bg='white', height=300)
        self.canvas_progreso.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Frame de estadísticas
        frame_stats = ttk.LabelFrame(frame_progreso, text="Estadísticas", padding="5")
        frame_stats.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.label_stats = ttk.Label(frame_stats, text="", font=('Arial', 10))
        self.label_stats.pack()
        
        # Frame de calendario
        frame_calendario = ttk.LabelFrame(frame_progreso, text="Últimos 7 días", padding="5")
        frame_calendario.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.label_calendario = ttk.Label(frame_calendario, text="", font=('Arial', 9))
        self.label_calendario.pack()
    
    def agregar_habito(self):
        nombre = self.entry_habito.get().strip()
        if not nombre:
            messagebox.showwarning("Advertencia", "Por favor ingresa un nombre para el hábito")
            return
        
        if nombre in [h['nombre'] for h in self.habitos]:
            messagebox.showwarning("Advertencia", "Este hábito ya existe")
            return
        
        nuevo_habito = {
            'nombre': nombre,
            'fecha_creacion': datetime.now().isoformat(),
            'total_completados': 0,
            'racha_actual': 0,
            'mejor_racha': 0
        }
        
        self.habitos.append(nuevo_habito)
        self.entry_habito.delete(0, tk.END)
        self.actualizar_lista_habitos()
        self.guardar_datos()
        messagebox.showinfo("Éxito", f"Hábito '{nombre}' agregado correctamente")
    
    def eliminar_habito(self):
        seleccion = self.tree_habitos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor selecciona un hábito para eliminar")
            return
        
        item = self.tree_habitos.item(seleccion[0])
        nombre_habito = item['values'][0]
        
        if messagebox.askyesno("Confirmar", f"¿Estás seguro de que quieres eliminar el hábito '{nombre_habito}'?"):
            self.habitos = [h for h in self.habitos if h['nombre'] != nombre_habito]
            if nombre_habito in self.registros:
                del self.registros[nombre_habito]
            self.actualizar_lista_habitos()
            self.actualizar_progreso()
            self.guardar_datos()
    
    def completar_habito(self):
        seleccion = self.tree_habitos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor selecciona un hábito para completar")
            return
        
        item = self.tree_habitos.item(seleccion[0])
        nombre_habito = item['values'][0]
        
        hoy = datetime.now().date()
        fecha_str = hoy.isoformat()
        
        # Verificar si ya se completó hoy
        if fecha_str in self.registros[nombre_habito]:
            messagebox.showinfo("Info", f"El hábito '{nombre_habito}' ya fue completado hoy")
            return
        
        # Agregar registro
        self.registros[nombre_habito].append(fecha_str)
        
        # Actualizar estadísticas del hábito
        for habito in self.habitos:
            if habito['nombre'] == nombre_habito:
                habito['total_completados'] += 1
                habito['racha_actual'] = self.calcular_racha_actual(nombre_habito)
                if habito['racha_actual'] > habito['mejor_racha']:
                    habito['mejor_racha'] = habito['racha_actual']
                break
        
        self.actualizar_lista_habitos()
        self.actualizar_progreso()
        self.guardar_datos()
        messagebox.showinfo("¡Excelente!", f"Hábito '{nombre_habito}' completado para hoy")
    
    def calcular_racha_actual(self, nombre_habito):
        if nombre_habito not in self.registros or not self.registros[nombre_habito]:
            return 0
        
        fechas = sorted([datetime.fromisoformat(f).date() for f in self.registros[nombre_habito]], reverse=True)
        hoy = datetime.now().date()
        racha = 0
        
        # Verificar si se completó hoy
        if hoy in fechas:
            racha = 1
            fecha_anterior = hoy - timedelta(days=1)
            
            for fecha in fechas[1:]:
                if fecha == fecha_anterior:
                    racha += 1
                    fecha_anterior = fecha - timedelta(days=1)
                else:
                    break
        
        return racha
    
    def actualizar_lista_habitos(self):
        # Limpiar lista
        for item in self.tree_habitos.get_children():
            self.tree_habitos.delete(item)
        
        # Agregar hábitos
        for habito in self.habitos:
            racha_actual = self.calcular_racha_actual(habito['nombre'])
            self.tree_habitos.insert('', 'end', values=(
                habito['nombre'],
                racha_actual,
                habito['total_completados']
            ))
    
    def actualizar_progreso(self):
        # Limpiar canvas
        self.canvas_progreso.delete("all")
        
        if not self.habitos:
            self.canvas_progreso.create_text(150, 150, text="No hay hábitos registrados", 
                                           font=('Arial', 12), fill='gray')
            self.label_stats.config(text="")
            self.label_calendario.config(text="")
            return
        
        # Calcular estadísticas
        total_habitos = len(self.habitos)
        total_completados_hoy = 0
        total_completados_semana = 0
        
        hoy = datetime.now().date()
        semana_atras = hoy - timedelta(days=6)
        
        for habito in self.habitos:
            nombre = habito['nombre']
            if hoy.isoformat() in self.registros[nombre]:
                total_completados_hoy += 1
            
            # Contar completados en la semana
            for fecha_str in self.registros[nombre]:
                fecha = datetime.fromisoformat(fecha_str).date()
                if semana_atras <= fecha <= hoy:
                    total_completados_semana += 1
        
        # Dibujar gráfico de barras simple
        if total_habitos > 0:
            porcentaje_hoy = (total_completados_hoy / total_habitos) * 100
            
            # Barra de progreso de hoy
            bar_width = 200
            bar_height = 20
            x = 50
            y = 50
            
            self.canvas_progreso.create_rectangle(x, y, x + bar_width, y + bar_height, 
                                                outline='black', fill='lightgray')
            
            progress_width = (porcentaje_hoy / 100) * bar_width
            color = 'green' if porcentaje_hoy >= 80 else 'orange' if porcentaje_hoy >= 50 else 'red'
            
            self.canvas_progreso.create_rectangle(x, y, x + progress_width, y + bar_height, 
                                                fill=color)
            
            self.canvas_progreso.create_text(x + bar_width/2, y - 10, 
                                           text=f"Hoy: {total_completados_hoy}/{total_habitos} ({porcentaje_hoy:.1f}%)",
                                           font=('Arial', 10, 'bold'))
        
        # Mostrar estadísticas
        stats_text = f"""Total de hábitos: {total_habitos}
Completados hoy: {total_completados_hoy}
Completados esta semana: {total_completados_semana}
Promedio diario: {total_completados_semana/7:.1f}"""
        
        self.label_stats.config(text=stats_text)
        
        # Mostrar calendario de últimos 7 días
        calendario_text = "Últimos 7 días:\n"
        for i in range(7):
            fecha = hoy - timedelta(days=i)
            fecha_str = fecha.isoformat()
            completados = sum(1 for habito in self.habitos 
                            if fecha_str in self.registros[habito['nombre']])
            calendario_text += f"{fecha.strftime('%d/%m')}: {completados}/{total_habitos}\n"
        
        self.label_calendario.config(text=calendario_text)
    
    def cargar_datos(self):
        if os.path.exists(self.archivo_datos):
            try:
                with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
                    self.habitos = datos.get('habitos', [])
                    self.registros = defaultdict(list, datos.get('registros', {}))
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar datos: {e}")
                self.habitos = []
                self.registros = defaultdict(list)
    
    def guardar_datos(self):
        try:
            datos = {
                'habitos': self.habitos,
                'registros': dict(self.registros)
            }
            with open(self.archivo_datos, 'w', encoding='utf-8') as f:
                json.dump(datos, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar datos: {e}")

def main():
    root = tk.Tk()
    app = AppHabitosSaludables(root)
    
    # Configurar cierre de ventana
    def on_closing():
        app.guardar_datos()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
