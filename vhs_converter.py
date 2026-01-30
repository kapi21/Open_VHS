#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VHS España 80s Video Converter
Transforma series modernas MKV 16:9 a experiencia VHS española de los 80
Optimizado para TV Sony Trinitron 4:3
"""

import os
import sys
import subprocess
import random
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tkinterdnd2 import DND_FILES, TkinterDnD
import threading
import re


class VHSConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("VHS España 80s Converter")
        self.root.geometry("700x600")
        self.root.configure(bg="#2b2b2b")
        
        # Variables
        self.input_file = None
        self.processing = False
        
        self.setup_ui()
        self.check_ffmpeg()
    
    def setup_ui(self):
        """Configura la interfaz gráfica"""
        # Título
        title_frame = tk.Frame(self.root, bg="#2b2b2b")
        title_frame.pack(pady=20)
        
        title = tk.Label(
            title_frame,
            text="📼 VHS ESPAÑA 80s CONVERTER",
            font=("Courier New", 18, "bold"),
            bg="#2b2b2b",
            fg="#ff6b35"
        )
        title.pack()
        
        subtitle = tk.Label(
            title_frame,
            text="Optimizado para Sony Trinitron 4:3 • PAL 720x576@25fps",
            font=("Courier New", 9),
            bg="#2b2b2b",
            fg="#aaaaaa"
        )
        subtitle.pack()
        
        # Zona de Drag & Drop
        drop_frame = tk.Frame(self.root, bg="#1a1a1a", relief=tk.RIDGE, bd=3)
        drop_frame.pack(pady=20, padx=40, fill=tk.BOTH, expand=True)
        
        self.drop_label = tk.Label(
            drop_frame,
            text="🎬 ARRASTRA AQUÍ TU ARCHIVO MKV\n\n(o haz clic para seleccionar)",
            font=("Courier New", 12),
            bg="#1a1a1a",
            fg="#00ff00",
            cursor="hand2",
            padx=20,
            pady=40
        )
        self.drop_label.pack(fill=tk.BOTH, expand=True)
        self.drop_label.bind("<Button-1>", self.select_file)
        
        # Configurar Drag & Drop
        self.drop_label.drop_target_register(DND_FILES)
        self.drop_label.dnd_bind('<<Drop>>', self.on_drop)
        
        # Información del archivo
        self.file_info = tk.Label(
            self.root,
            text="",
            font=("Courier New", 9),
            bg="#2b2b2b",
            fg="#ffff00"
        )
        self.file_info.pack(pady=5)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(
            self.root,
            mode='indeterminate',
            length=600
        )
        self.progress.pack(pady=10)
        
        # Botón de conversión
        self.convert_btn = tk.Button(
            self.root,
            text="▶ CONVERTIR A VHS",
            font=("Courier New", 12, "bold"),
            bg="#ff6b35",
            fg="white",
            activebackground="#ff8555",
            activeforeground="white",
            cursor="hand2",
            state=tk.DISABLED,
            command=self.start_conversion
        )
        self.convert_btn.pack(pady=10)
        
        # Área de log
        log_frame = tk.Frame(self.root, bg="#2b2b2b")
        log_frame.pack(pady=10, padx=40, fill=tk.BOTH, expand=True)
        
        log_label = tk.Label(
            log_frame,
            text="📝 LOG DE PROCESO:",
            font=("Courier New", 9, "bold"),
            bg="#2b2b2b",
            fg="#aaaaaa"
        )
        log_label.pack(anchor=tk.W)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=8,
            font=("Courier New", 8),
            bg="#1a1a1a",
            fg="#00ff00",
            insertbackground="white"
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def check_ffmpeg(self):
        """Verifica que FFmpeg esté instalado"""
        try:
            result = subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            if result.returncode == 0:
                self.log("✓ FFmpeg detectado correctamente")
                version = result.stdout.split('\n')[0]
                self.log(f"  {version}")
            else:
                raise Exception("FFmpeg no responde")
        except Exception as e:
            self.log("✗ ERROR: FFmpeg no está instalado o no está en PATH")
            messagebox.showerror(
                "FFmpeg no encontrado",
                "Por favor, instala FFmpeg y añádelo al PATH del sistema.\n\n"
                "Descarga: https://ffmpeg.org/download.html"
            )
    
    def select_file(self, event=None):
        """Abre diálogo para seleccionar archivo"""
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            title="Selecciona archivo MKV",
            filetypes=[("Archivos MKV", "*.mkv"), ("Todos los archivos", "*.*")]
        )
        if filename:
            self.set_input_file(filename)
    
    def on_drop(self, event):
        """Maneja el evento de arrastrar y soltar"""
        files = self.root.tk.splitlist(event.data)
        if files:
            self.set_input_file(files[0])
    
    def set_input_file(self, filepath):
        """Establece el archivo de entrada"""
        # Limpiar las llaves que a veces añade tkinter en Windows
        filepath = filepath.strip('{}')
        
        if not os.path.exists(filepath):
            messagebox.showerror("Error", "El archivo no existe")
            return
        
        if not filepath.lower().endswith('.mkv'):
            messagebox.showwarning("Advertencia", "Se recomienda usar archivos MKV")
        
        self.input_file = filepath
        filename = os.path.basename(filepath)
        filesize = os.path.getsize(filepath) / (1024 * 1024)  # MB
        
        self.drop_label.config(
            text=f"✓ ARCHIVO CARGADO:\n{filename}\n({filesize:.1f} MB)",
            fg="#00ff00"
        )
        self.file_info.config(text=f"📁 {filepath}")
        self.convert_btn.config(state=tk.NORMAL)
        self.log(f"✓ Archivo cargado: {filename}")
    
    def log(self, message):
        """Añade mensaje al log"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def start_conversion(self):
        """Inicia el proceso de conversión en un hilo separado"""
        if self.processing:
            return
        
        self.processing = True
        self.convert_btn.config(state=tk.DISABLED)
        self.progress.start(10)
        
        # Ejecutar conversión en hilo separado para no bloquear UI
        thread = threading.Thread(target=self.convert_video, daemon=True)
        thread.start()
    
    def convert_video(self):
        """Realiza la conversión del video"""
        try:
            # Generar nombre de salida
            base_name = os.path.splitext(os.path.basename(self.input_file))[0]
            output_dir = os.path.dirname(self.input_file)
            output_file = os.path.join(output_dir, f"{base_name}_VHS.mp4")
            
            self.log("\n" + "="*60)
            self.log("🎬 INICIANDO CONVERSIÓN VHS ESPAÑA 80s")
            self.log("="*60)
            
            # Construir filtros FFmpeg
            # 1. Center crop 16:9 a 4:3 (asumiendo 1920x1080 o 1280x720)
            # Para 1920x1080: crop=1440:1080:240:0 -> scale=720:576
            # Para 1280x720: crop=960:720:160:0 -> scale=720:576
            # Usamos un filtro adaptativo
            
            video_filters = [
                # Crop center para 4:3 (adaptativo)
                "crop=ih*4/3:ih:(iw-ih*4/3)/2:0",
                # Scale a PAL
                "scale=720:576:flags=lanczos",
                # Reducir saturación 25%
                "eq=saturation=0.75",
                # Ruido analógico VHS
                "noise=alls=12:allf=t+u",
                # Desenfoque suave para efecto VHS
                "unsharp=5:5:0.5:3:3:0.0",
                # Forzar 25fps
                "fps=25"
            ]
            
            filter_complex = ",".join(video_filters)
            
            # Construir comando FFmpeg
            self.log("📼 Procesando video...")
            
            cmd = [
                "ffmpeg", "-i", self.input_file,
                "-vf", filter_complex,
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "20",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "192k",
                "-af", "volume=-3dB",
                "-y", output_file
            ]
            
            self.run_ffmpeg(cmd)
            
            self.log("\n" + "="*60)
            self.log("✓ CONVERSIÓN COMPLETADA")
            self.log(f"📁 Archivo guardado: {output_file}")
            self.log("="*60)
            
            # Mostrar mensaje de éxito
            self.root.after(0, lambda: messagebox.showinfo(
                "¡Conversión completada!",
                f"Tu video VHS está listo:\n\n{output_file}\n\n"
                "¡Disfruta de la experiencia España 80s en tu Trinitron!"
            ))
            
        except Exception as e:
            self.log(f"\n✗ ERROR: {str(e)}")
            self.root.after(0, lambda: messagebox.showerror(
                "Error en conversión",
                f"Ha ocurrido un error:\n\n{str(e)}"
            ))
        
        finally:
            self.processing = False
            self.root.after(0, self.progress.stop)
            self.root.after(0, lambda: self.convert_btn.config(state=tk.NORMAL))
    
    def run_ffmpeg(self, cmd):
        """Ejecuta comando FFmpeg y muestra progreso"""
        creationflags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            creationflags=creationflags
        )
        
        # Leer salida en tiempo real
        for line in process.stdout:
            line = line.strip()
            # Filtrar solo líneas relevantes de progreso
            if 'frame=' in line or 'time=' in line:
                # Extraer tiempo procesado
                time_match = re.search(r'time=(\d+:\d+:\d+\.\d+)', line)
                if time_match:
                    self.log(f"  ⏱ {time_match.group(1)}")
        
        process.wait()
        
        if process.returncode != 0:
            raise Exception(f"FFmpeg falló con código {process.returncode}")


def main():
    """Función principal"""
    root = TkinterDnD.Tk()
    app = VHSConverter(root)
    root.mainloop()


if __name__ == "__main__":
    main()
