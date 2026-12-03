# VHS España 80s Converter

Herramienta de procesamiento de video que transforma series modernas a una experiencia VHS española de los 80, optimizada para TV Sony Trinitron 4:3.

## Características

- **Transformación 4:3**: scale + center crop (cualquier aspect ratio de entrada)
- **Standard PAL**: 720x576 @ 25fps con `-aspect 4:3`
- **Filtros VHS**:
  - Reducción de saturación 25%
  - Ruido analógico (`noise`)
  - Desenfoque suave (`unsharp`)
- **Audio**: volumen `-3dB` (AAC 192kbps)
- **Codec**: H.264 `yuv420p`
- **GUI Drag & Drop** o conversión por **CLI**

## Requisitos

### 1. Python 3.7+
https://www.python.org/downloads/

### 2. FFmpeg
Debe estar instalado y en el PATH (`ffmpeg -version`).

#### Windows
1. Descarga: https://www.gyan.dev/ffmpeg/builds/
2. Extrae y añade la carpeta `bin` al PATH
3. Verifica: `ffmpeg -version`

#### Linux/Mac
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

## Uso

### GUI (solo frontend, sin CMD)
Doble clic en **`VHS_Converter.bat`** (lanza `VHS_Converter.vbs` + `pythonw`).
También puedes usar **`ST VHS.lnk`**, que ya lleva icono de cinta VHS.

También: `python vhs_converter.py` (puede abrir consola si usas `python`).

- Cola multiarchivo (arrastrar / añadir)
- Salida: junto al original o carpeta elegida
- UI clara estilo Apple (tarjetas blancas, azul `#0071E3`, icono VHS)

1. Arrastra un video (MKV, MP4, AVI, MOV, M4V, WEBM) o selecciónalo
2. Clic en **Convertir**
3. Salida: `nombre_original_VHS.mp4` en la misma carpeta

### Presets (GUI o CLI)
| Preset | Efecto |
|--------|--------|
| `suave` | Menos ruido/saturación |
| `clasico` | Look por defecto (recomendado) |
| `machacado` | Más ruido, blur y audio “cinta” |

### Ritual canal e intros
- **Canal** (por defecto ON): nieve ~2s + azul ~1.5s al inicio y al final
- **Intros**: pon videos en `intros/` y elige Ninguna / Aleatoria / Fija en la GUI

### CLI / prueba
```bash
python vhs_converter.py "ruta\al\video.mkv"
python vhs_converter.py --preset machacado --canal --intro aleatoria "ruta\al\video.mkv"
python vhs_converter.py --no-canal --intro ninguna "ruta\al\video.mkv"
python vhs_converter.py --intro-file "intros\aviso.mp4" "ruta\al\video.mkv"
```

## Especificaciones técnicas

| Parámetro | Valor |
|-----------|-------|
| Resolución | 720x576 (PAL) |
| Framerate | 25fps |
| Aspect Ratio | 4:3 (`-aspect 4:3`) |
| Video Codec | H.264 (yuv420p), CRF 20 |
| Audio Codec | AAC 192kbps |
| Audio | `volume=-3dB` |
| Crop | scale cover + crop centro a 720x576 |

### Filtros aplicados
```
1. scale=720:576:force_original_aspect_ratio=increase:flags=lanczos
2. crop=720:576
3. eq=saturation=0.75
4. noise=alls=12:allf=t+u
5. unsharp=5:5:0.5:3:3:0.0
6. fps=25
```

## Solución de problemas

### "FFmpeg no encontrado"
- `ffmpeg -version` en una terminal nueva
- Reinicia el terminal tras cambiar el PATH

### "El video se ve estirado"
- La app fija `-aspect 4:3`. Comprueba que el reproductor/TV respete el DAR.
- Si la fuente ya venía mal señalizada, el resultado puede heredar rarezas de SAR.

### "El audio suena distorsionado"
- El script baja el volumen `-3dB`. Si hace falta más margen, cambia `volume=-3dB` a `volume=-6dB` en el código.

## Notas

- Tiempo de proceso: depende de duración y CPU
- Si ya existe `*_VHS.mp4`, la GUI pregunta antes de sobrescribir; la CLI sobrescribe con `-y`
- Calidad: CRF 20

## Optimizado para

- TV Sony Trinitron 4:3
- PAL (España / Europa)
- Estética VHS 80s–90s

## Licencia

Proyecto de código abierto. Úsalo libremente para conversiones VHS nostálgicas.
