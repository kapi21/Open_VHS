# HANDOFF - ST_VHS (VHS España 80s Converter)

_Última actualización: 2026-12-03_

## Última sesión
2026-12-03 — Bugs, roadmap sesiones 1–3, UI Apple + icono VHS, push a GitHub; queda pulir interfaz.

## Objetivo
Convertir vídeos a estética VHS española 80s (PAL 720x576@25fps, 4:3) para TV Sony Trinitron, con GUI Tkinter drag & drop y CLI.

## Estado
- Repo: `https://github.com/kapi21/Open_VHS.git` · rama `master`.
- Release: `releases/ST_VHS-1.2-alpha.zip` (v1.2-alpha).
- Hecho: motor estable; presets; progreso/cancelar; canal+intros; cola; launcher sin CMD; icono VHS; zip de release.
- Pendiente (prioridad #1): **Pulir la interfaz** (Apple-feel real: espaciado, tipografía, estados vacíos, feedback, densidad, detalles UX).
- Después: tracking/croma/jitter + OSD (resto fidelidad VHS / ROADMAP fase 1–2).
- Bloqueos / dudas: Ninguno.

## Decisiones tomadas
- Crop: `scale=...:force_original_aspect_ratio=increase` + `crop=720:576`.
- Salida `*_VHS.mp4`; GUI pregunta overwrite; CLI `-y`.
- UI updates solo vía hilo principal (`after` / `ui_call`).
- Launcher: `VHS_Converter.bat` → `VHS_Converter.vbs` → `pythonw`.
- Abrir preferible con `ST VHS.lnk` (icono de cinta).
- Videos en `intros/` no van a git (`.gitignore` `*.mp4`).

## Archivos y carpetas clave
- `vhs_converter.py`: GUI + CLI + FFmpeg
- `VHS_Converter.bat` / `VHS_Converter.vbs`: launcher sin consola
- `ST VHS.lnk`: acceso directo con icono
- `assets/st_vhs.ico` / `assets/st_vhs.png`
- `intros/`: intros opcionales
- `ROADMAP.md` / `README.md`

## Cómo verificar / retomar
1. `pip install -r requirements.txt`
2. `ffmpeg -version`
3. GUI: `ST VHS.lnk` o `VHS_Converter.bat`
4. CLI: `python vhs_converter.py --output-dir "D:\out" "video.mkv"`

## Riesgos
- DAR 4:3: algunos reproductores ignoran aspect → se fija `-aspect 4:3`.
- UI usable pero **no pulida**; usuario lo dejó explícitamente pendiente.

## Historial
- 2026-12-03: Cierre sesión — handoff deja pulido UI como próximo paso; código ya en origin/master (`e417e6b`).
- 2026-12-03: Bugs + ROADMAP; sesiones 1–3; UI/icono; push.
