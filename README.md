# 📼 VHS España 80s Converter

Herramienta de procesamiento de video que transforma series modernas en formato MKV 16:9 a una experiencia VHS española de los 80, optimizada para TV Sony Trinitron 4:3.

## ✨ Características

- **Transformación 4:3**: Center crop automático para eliminar barras negras
- **Standard PAL**: Conversión a 720x576 @ 25fps
- **Filtros VHS Auténticos**:
  - Reducción de saturación 25%
  - Ruido analógico (noise filter)
  - Desenfoque suave para eliminar nitidez digital
- **Normalización de Audio**: -3dB para altavoces Trinitron
- **Codec Compatible**: H.264 con yuv420p
- **Interfaz Drag & Drop**: Arrastra y suelta tus archivos MKV

## 📋 Requisitos

### 1. Python 3.7+
Descarga desde: https://www.python.org/downloads/

### 2. FFmpeg
**IMPORTANTE**: FFmpeg debe estar instalado y en el PATH del sistema.

#### Windows:
1. Descarga FFmpeg: https://www.gyan.dev/ffmpeg/builds/
2. Extrae el archivo ZIP
3. Añade la carpeta `bin` al PATH:
   - Busca "Variables de entorno" en Windows
   - Edita la variable `Path`
   - Añade la ruta a `ffmpeg\bin`
4. Verifica en CMD: `ffmpeg -version`

#### Linux/Mac:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS (Homebrew)
brew install ffmpeg
```

### 3. Dependencias Python
```bash
pip install -r requirements.txt
```

## 🚀 Uso

### Ejecución
```bash
python vhs_converter.py
```

### Proceso
1. **Arrastra** tu archivo MKV a la ventana (o haz clic para seleccionar)
2. **Haz clic** en "▶ CONVERTIR A VHS"
3. **Espera** a que termine el procesamiento
4. El archivo se guardará como `nombre_original_VHS.mp4` en la misma carpeta

### Añadir Intros Vintage
1. Crea una carpeta llamada `intros` junto al script
2. Añade tus videos de intro (formatos: MP4, MKV, AVI, MOV)
3. El script seleccionará uno aleatoriamente para cada conversión

**Ejemplos de intros**:
- Avisos legales del Ministerio de Cultura
- Idents de TVE, Antena 3, Tele 5
- Logos de distribuidoras VHS
- Advertencias anti-piratería

## 🎨 Especificaciones Técnicas

| Parámetro | Valor |
|-----------|-------|
| **Resolución** | 720x576 (PAL) |
| **Framerate** | 25fps |
| **Aspect Ratio** | 4:3 |
| **Video Codec** | H.264 (yuv420p) |
| **Audio Codec** | AAC 192kbps |
### Audio Normalization

```python
# Reducción de volumen a -3dB (previene distorsión en Trinitron)
volume=-3dB
```

| **Crop Method** | Center crop (16:9 → 4:3) |

### Filtros Aplicados
```
1. crop=ih*4/3:ih:(iw-ih*4/3)/2:0  # Center crop adaptativo
2. scale=720:576:flags=lanczos     # Escala PAL
3. eq=saturation=0.75              # Reducción saturación 25%
4. noise=alls=12:allf=t+u          # Ruido analógico VHS
5. unsharp=5:5:0.5:3:3:0.0         # Desenfoque suave
6. fps=25                          # Forzar 25fps PAL
```

## 🔧 Solución de Problemas

### "FFmpeg no encontrado"
- Verifica que FFmpeg esté instalado: `ffmpeg -version`
- Asegúrate de que está en el PATH del sistema
- Reinicia el terminal/CMD después de añadir al PATH

### "El video se ve estirado"
- El script está optimizado para videos 16:9 (1920x1080, 1280x720)
- Si tu video tiene otro aspect ratio, ajusta el filtro `crop` en el código

### "No se añade la intro"
- Verifica que la carpeta `intros` existe
- Comprueba que los archivos tienen extensión válida (.mp4, .mkv, .avi, .mov)
- Revisa el log para ver si se detectó la intro

### "El audio suena distorsionado"
- El script normaliza a -3dB para evitar distorsión en Trinitron
- Si aún hay problemas, reduce el valor en el parámetro `TP=-3` a `TP=-6`

## 📝 Notas

- **Tiempo de procesamiento**: Depende de la duración del video y potencia del PC
- **Espacio en disco**: El archivo de salida será aproximadamente del mismo tamaño que el original
- **Calidad**: Se usa CRF 20 (alta calidad) para mantener detalles VHS

## 🎯 Optimizado para

- **TV**: Sony Trinitron 4:3 (cualquier modelo)
- **Formato**: PAL (España, Europa)
- **Época**: Estética VHS años 80-90
- **Experiencia**: Nostalgia auténtica de videoclub español

## 📜 Licencia

Proyecto de código abierto. Úsalo libremente para tus conversiones VHS nostálgicas.

---

**¡Disfruta de tus series modernas con el encanto del VHS español de los 80!** 📼✨
