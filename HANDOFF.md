# HANDOFF - ST_VHS (VHS España 80s Converter)

_Última actualización: 2026-03-12_

## Objetivo
Convertir vídeos a estética VHS española 80s (PAL 720x576@25fps, 4:3) para TV Sony Trinitron, con GUI Tkinter drag & drop y CLI.

## Estado
- Hecho: Bugs corregidos; sesiones 1–3 (presets, progreso/cancelar, canal/intros, cola, carpeta salida); launcher sin CMD; icono VHS; push a `origin/master`.
- Pendiente (prioridad): **Pulir la interfaz** (más Apple-feel, espaciado, tipografía, estados vacíos, feedback visual, detalles UX).
- Después: Sesión 4 — tracking/croma/jitter + OSD (resto fidelidad VHS).
- Bloqueos / dudas: Ninguno.

## Decisiones tomadas
- Crop vía `scale=...:force_original_aspect_ratio=increase` + `crop=720:576`.
- Salida `*_VHS.mp4`; GUI pregunta si existe; CLI usa `-y`.
- Logs/UI desde hilo worker solo vía `root.after` / `ui_call`.
- Launcher: `VHS_Converter.bat` → `VHS_Converter.vbs` → `pythonw` (sin consola).
- Acceso directo preferido: `ST VHS.lnk` (icono de cinta).

## Archivos y carpetas clave
- `vhs_converter.py`: GUI + CLI + FFmpeg
- `VHS_Converter.bat` / `VHS_Converter.vbs`: launcher GUI sin consola
- `ST VHS.lnk`: acceso directo con icono
- `assets/st_vhs.ico` / `assets/st_vhs.png`: icono cinta VHS
- `intros/`: intros opcionales (los `.mp4` están en `.gitignore`)
- `ROADMAP.md` / `README.md`

## Cómo verificar / retomar
1. `pip install -r requirements.txt`
2. `ffmpeg -version`
3. GUI: doble clic `ST VHS.lnk` o `VHS_Converter.bat`
4. CLI: `python vhs_converter.py --output-dir "D:\out" "video.mkv"`

## Riesgos
- Reproductores que ignoren DAR pueden mostrar 720x576 “estirado”; por eso se fija `-aspect 4:3`.
- La UI Apple-feel actual es usable pero **sigue pendiente de pulido visual/UX**.

## Historial
- 2026-03-12: Bugs + ROADMAP; sesiones 1–3; UI/icono; pendiente explícito de pulir interfaz; push.
