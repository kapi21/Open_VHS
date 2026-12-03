# HANDOFF - ST_VHS (VHS España 80s Converter)

_Última actualización: 2026-12-03_

## Última sesión
2026-12-03 — Release **1.2-alpha** publicada en GitHub; próximo paso: pulir interfaz.

## Objetivo
Convertir vídeos a estética VHS española 80s (PAL 720x576@25fps, 4:3) para TV Sony Trinitron, con GUI Tkinter drag & drop y CLI.

## Estado
- Repo: `https://github.com/kapi21/Open_VHS.git` · rama `master` · commit `badcd1b` (al día con origin).
- Release: https://github.com/kapi21/Open_VHS/releases/tag/v1.2-alpha  
  Zip local: `releases/ST_VHS-1.2-alpha.zip`
- Hecho: motor estable; presets; progreso/cancelar; canal+intros; cola; launcher sin CMD; icono VHS; zip + GitHub prerelease.
- Pendiente (prioridad #1): **Pulir la interfaz** (Apple-feel: espaciado, tipografía, estados vacíos, feedback, densidad, UX).
- Después: tracking/croma/jitter + OSD (ROADMAP fase 1–2).
- Bloqueos / dudas: Ninguno.

## Decisiones tomadas
- Crop: `scale=...:force_original_aspect_ratio=increase` + `crop=720:576`.
- Salida `*_VHS.mp4`; GUI pregunta overwrite; CLI `-y`.
- UI updates solo vía hilo principal (`after` / `ui_call`).
- Launcher: `VHS_Converter.bat` → `VHS_Converter.vbs` → `pythonw`.
- Abrir preferible con `ST VHS.lnk`.
- `releases/*/` (carpeta descomprimida) en `.gitignore`; el `.zip` sí se versiona.
- Videos `*.mp4` fuera de git (salvo dentro del zip de release).

## Archivos y carpetas clave
- `vhs_converter.py`: GUI + CLI + FFmpeg
- `VHS_Converter.bat` / `VHS_Converter.vbs`: launcher sin consola
- `ST VHS.lnk`: acceso directo con icono
- `assets/st_vhs.ico` / `assets/st_vhs.png`
- `releases/ST_VHS-1.2-alpha.zip`
- `intros/` · `ROADMAP.md` · `README.md`

## Cómo verificar / retomar
1. `pip install -r requirements.txt`
2. `ffmpeg -version`
3. GUI: `ST VHS.lnk` o `VHS_Converter.bat`
4. CLI: `python vhs_converter.py --output-dir "D:\out" "video.mkv"`
5. Release: https://github.com/kapi21/Open_VHS/releases/tag/v1.2-alpha

## Riesgos
- DAR 4:3: algunos reproductores ignoran aspect → `-aspect 4:3`.
- UI usable pero **no pulida** (pendiente explícito).

## Historial
- 2026-12-03 (cierre): release v1.2-alpha en GitHub (`badcd1b`); pendiente pulir UI.
- 2026-12-03: bugs + sesiones 1–3 + UI/icono + push.
