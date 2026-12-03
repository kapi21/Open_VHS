# ROADMAP — ST_VHS (VHS España 80s Converter)

_Última actualización: 2026-12-03_

Objetivo del producto: que un capítulo moderno se sienta como un VHS grabado de la tele española de los 80/90, listo para una Trinitron 4:3.

---

## Hecho (base estable)

- [x] GUI Tkinter + drag & drop (`tkinterdnd2`)
- [x] CLI / `--test`
- [x] Pipeline PAL 720×576 @ 25 fps, crop 4:3, filtros VHS básicos
- [x] Audio `-3dB`, H.264 + AAC
- [x] Hardening: hilos seguros, cancelación al cerrar, overwrite, docs
- [x] Release **v1.2-alpha** — https://github.com/kapi21/Open_VHS/releases/tag/v1.2-alpha

---

## Fase 1 — Experiencia VHS más creíble _(prioridad alta)_

- [x] **Presets de intensidad**: Suave / Clásico / Machacado (GUI + `--preset`)
- [x] **Barra de progreso real** (% / tiempo vía `ffprobe` + parseo de `time=`)
- [x] **Cancelar conversión** (botón + limpia parcial)
- [ ] **Tracking horizontal / “head switching”**: bandas inferiores, tirones ocasionales
- [ ] **Croma sangrante y blur de color** (chroma lowpass tipo VHS-C / SP)
- [ ] **Jitter / wiggle vertical** sutil (líneas que bailan)
- [ ] **Scanlines opcionales** (sutiles; en CRT real a veces sobran)
- [ ] **Audio “cinta” avanzado**: hiss / wow-flutter (Machacado ya tiene high/low-pass)

## Fase 2 — Ritual videoclub español _(prioridad alta)_

- [x] **Intros opcionales** (carpeta `intros/`) + CLI `--intro` / `--intro-file`
- [x] **Selector de intro** (aleatoria / fija / ninguna) en la GUI
- [x] **Pantalla azul + nieve** al inicio/final (`--canal` / checkbox)
- [ ] **Contador VHS / OSD** opcional (reloj esquina, “PLAY ▶”, “SP”)
- [ ] **Modo “grabación de madrugada”**: franjas de publicidad o “fin de emisión” cortos (assets propios)

## Fase 3 — Lote y productividad _(prioridad media)_

- [x] **Cola de archivos** (varios → varios `*_VHS.mp4`)
- [x] **Carpeta de salida** configurable (junto al original / carpeta…)
- [x] **UI Apple-feel** + launcher sin consola (`VHS_Converter.vbs` / `.bat`)
- [x] **Icono VHS** (`assets/st_vhs.ico`, `assets/st_vhs.png`, `ST VHS.lnk`)
- [ ] **Nombre de archivo** con plantilla (`{nombre}_VHS_PAL.mp4`)
- [ ] **Perfiles guardados** en JSON (filtros + audio + intro)
- [ ] **Estimación de tamaño / duración** antes de convertir
- [ ] **Abrir carpeta al terminar** / “reproducir resultado”

## Fase 4 — Fidelidad técnica PAL / CRT _(prioridad media)_

- [ ] **Opción interlaced** (`tff`/`bff`) para CRTs que lo aprecian
- [ ] **SAR/DAR explícitos** (p. ej. 720×576 con PAR 12:11 / 16:11 según modo)
- [ ] **Detección automática de letterbox** vs pillarbox (no crop a ciegas)
- [ ] **Preset “Trinitron”** vs **“VHS doméstico”** vs **“Emisión TVE”**
- [ ] **Export MKV** además de MP4 (útil para Plex/Kodi local)

## Fase 5 — UI / empaque Windows _(prioridad alta ahora)_

- [ ] **Pulir interfaz Apple-feel** (espaciado, tipografía, densidad, estados vacíos, feedback) — **siguiente**
- [ ] **Tema visual “magnetoscopio”** (LED, botones PLAY/STOP/EJECT)
- [ ] **Vista previa** de 5–10 s antes del render completo
- [x] **Cancelar conversión** con botón (hecho en sesión 1)
- [ ] **Instalador / portable**: venv + FFmpeg embebido o comprobación guiada
- [ ] **Asociación de archivos** / “Abrir con VHS Converter”
- [x] Icono `.ico` y metadatos de ventana

## Fase 6 — Extras divertidos _(backlog / nice-to-have)_

- [ ] **Modo teletext / subtítulos quemados** estilo 90s (si hay SRT)
- [ ] **“Cinta rayada”** aleatoria (dropouts de luminancia)
- [ ] **Simular cambio de canal** entre intros y episodio
- [ ] **Generar carátula imprimible** (J-card VHS) con título + fotograma
- [ ] **Modo NTSC** (480i / 29.97) por si alguien tiene CRT americano
- [ ] **Integración “carpeta vigía”**: todo lo que caiga en `inbox/` se convierte
- [ ] **Preset “pirata de videoclub”**: generación + tracking agresivo + hiss

---

## Ideas de producto (más allá del convertidor)

| Idea | Por qué |
|------|---------|
| Pack de assets libres `intros/` | Diferencia nostalgia ES vs filtro genérico |
| Galería “antes/después” en README | Vende el look Trinitron |
| Perfil “serie noche” vs “cine domingo” | Dos vibes distintas sin tocar sliders |
| Script `make_demo.bat` | 30 s de prueba siempre a mano |
| Changelog corto por versión | Facilita retomar entre sesiones |

---

## Orden sugerido (próximas 3 sesiones)

1. ~~Progreso real + Cancelar + presets~~ ✅
2. ~~Intros opcionales + nieve/azul de canal~~ ✅
3. ~~Cola multiarchivo + carpeta de salida + UI Apple~~ ✅
4. **Pulir interfaz** (Apple-feel: espaciado, tipografía, estados vacíos, feedback UX) — prioridad del usuario
5. **Tracking / croma / jitter** (resto Fase 1) + OSD VHS

---

## Fuera de alcance (por ahora)

- Streaming / subida a redes
- DRM / rip de discos comerciales
- App móvil
- IA para “detectar época” del contenido
