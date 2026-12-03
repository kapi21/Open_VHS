# Prueba VHS Converter - Resultados

## Versión actual
Conversión directa a VHS (sin intros). GUI + CLI.

### Especificaciones
| Parámetro | Valor |
|-----------|-------|
| Aspect Ratio | 4:3 (scale cover + crop + `-aspect 4:3`) |
| Resolución | 720x576 (PAL) |
| FPS | 25 |
| Audio | `-3dB` (volume) |
| Estética | Saturación -25%, ruido, unsharp |

## Cómo probar
```bat
VHS_Converter.bat
test_converter.bat "ruta\video.mkv"
python vhs_converter.py --test "ruta\video.mkv"
```
