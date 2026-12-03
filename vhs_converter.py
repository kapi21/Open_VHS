#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VHS España 80s Video Converter
GUI Apple-inspired + cola multiarchivo. Motor FFmpeg PAL 4:3 / Trinitron.
"""

import argparse
import os
import random
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

VIDEO_EXTENSIONS = {".mkv", ".mp4", ".avi", ".mov", ".m4v", ".webm"}

APP_DIR = os.path.dirname(os.path.abspath(__file__))
INTROS_DIR = os.path.join(APP_DIR, "intros")
ASSETS_DIR = os.path.join(APP_DIR, "assets")
ICON_ICO = os.path.join(ASSETS_DIR, "st_vhs.ico")
ICON_PNG = os.path.join(ASSETS_DIR, "st_vhs.png")

SNOW_DURATION = 2.0
BLUE_DURATION = 1.5

# Apple-inspired palette
C = {
    "bg": "#F5F5F7",
    "surface": "#FFFFFF",
    "text": "#1D1D1F",
    "secondary": "#6E6E73",
    "tertiary": "#A1A1A6",
    "border": "#D2D2D7",
    "fill": "#E8E8ED",
    "accent": "#0071E3",
    "accent_press": "#0077ED",
    "danger": "#FF3B30",
    "success": "#34C759",
    "segment": "#E8E8ED",
    "segment_on": "#FFFFFF",
}

FONT = "Segoe UI"
FONT_DISPLAY = "Segoe UI Semibold"

PRESETS = {
    "suave": {
        "label": "Suave",
        "saturation": 0.85,
        "noise": 6,
        "unsharp": "5:5:0.3:3:3:0.0",
        "extra_vf": [],
        "af": "volume=-2dB",
    },
    "clasico": {
        "label": "Clásico",
        "saturation": 0.75,
        "noise": 12,
        "unsharp": "5:5:0.5:3:3:0.0",
        "extra_vf": [],
        "af": "volume=-3dB",
    },
    "machacado": {
        "label": "Machacado",
        "saturation": 0.55,
        "noise": 22,
        "unsharp": "5:5:-0.4:3:3:0.0",
        "extra_vf": ["gblur=sigma=0.55"],
        "af": "volume=-4dB,highpass=f=80,lowpass=f=11000",
    },
}
DEFAULT_PRESET = "clasico"
INTRO_MODES = ("ninguna", "aleatoria", "fija")


class ConversionCancelled(Exception):
    pass


def build_output_path(input_file, output_dir=None):
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    out = output_dir or os.path.dirname(input_file) or "."
    os.makedirs(out, exist_ok=True)
    return os.path.join(out, f"{base_name}_VHS.mp4")


def ensure_intros_dir():
    os.makedirs(INTROS_DIR, exist_ok=True)
    readme = os.path.join(INTROS_DIR, "README.txt")
    if not os.path.isfile(readme):
        with open(readme, "w", encoding="utf-8") as fh:
            fh.write(
                "Coloca aquí intros vintage (MP4, MKV, AVI, MOV…).\n"
                "Ejemplos: avisos Ministerio de Cultura, idents TVE/A3/T5, anti-copia.\n"
            )


def list_intro_files():
    ensure_intros_dir()
    files = []
    for name in sorted(os.listdir(INTROS_DIR)):
        path = os.path.join(INTROS_DIR, name)
        if os.path.isfile(path) and os.path.splitext(name)[1].lower() in VIDEO_EXTENSIONS:
            files.append(path)
    return files


def resolve_intro_path(mode, fixed_path=None):
    mode = (mode or "ninguna").lower()
    if mode == "ninguna":
        return None
    files = list_intro_files()
    if mode == "aleatoria":
        return random.choice(files) if files else None
    if mode == "fija":
        if fixed_path and os.path.isfile(fixed_path):
            return fixed_path
        return files[0] if files else None
    return None


def ffmpeg_creationflags():
    return subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


def check_ffmpeg_available():
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=ffmpeg_creationflags(),
        )
        if result.returncode != 0:
            return False, None
        return True, (result.stdout or "").split("\n")[0]
    except OSError:
        return False, None


def parse_ffmpeg_time(stamp):
    parts = stamp.split(":")
    if len(parts) != 3:
        return None
    try:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    except ValueError:
        return None


def format_seconds(seconds):
    if seconds is None or seconds < 0:
        return "--:--:--"
    total = int(seconds)
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def probe_duration(input_file):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        input_file,
    ]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
            creationflags=ffmpeg_creationflags(),
        )
        if result.returncode != 0:
            return None
        value = (result.stdout or "").strip()
        if not value or value.upper() == "N/A":
            return None
        duration = float(value)
        return duration if duration > 0 else None
    except (OSError, ValueError):
        return None


def probe_has_audio(input_file):
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=codec_type", "-of", "csv=p=0", input_file,
    ]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
            creationflags=ffmpeg_creationflags(),
        )
        return result.returncode == 0 and bool((result.stdout or "").strip())
    except OSError:
        return False


def build_video_filter_body(preset_key, scale_crop=True):
    preset = PRESETS[preset_key]
    parts = []
    if scale_crop:
        parts.extend([
            "scale=720:576:force_original_aspect_ratio=increase:flags=lanczos",
            "crop=720:576",
        ])
    else:
        parts.append("scale=720:576:flags=lanczos")
    parts.extend([
        f"eq=saturation={preset['saturation']}",
        f"noise=alls={preset['noise']}:allf=t+u",
        f"unsharp={preset['unsharp']}",
    ])
    parts.extend(preset.get("extra_vf") or [])
    parts.extend(["fps=25", "format=yuv420p", "setsar=1", "setdar=4/3"])
    return ",".join(parts)


def build_audio_filter_body(preset_key):
    preset = PRESETS[preset_key]
    return (
        "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
        f"{preset['af']},aresample=48000"
    )


def estimate_total_duration(main_duration, intro_path=None, canal=True):
    total = main_duration or 0.0
    if canal:
        total += 2 * (SNOW_DURATION + BLUE_DURATION)
    if intro_path:
        total += probe_duration(intro_path) or 0.0
    return total if total > 0 else None


def build_ffmpeg_cmd(
    input_file, output_file, preset_key=DEFAULT_PRESET, intro_path=None, canal=True,
):
    if preset_key not in PRESETS:
        raise ValueError(f"Preset desconocido: {preset_key}")

    if not canal and not intro_path:
        return [
            "ffmpeg", "-hide_banner", "-i", input_file,
            "-vf", build_video_filter_body(preset_key, True),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-aspect", "4:3",
            "-c:a", "aac", "-b:a", "192k",
            "-af", PRESETS[preset_key]["af"], "-y", output_file,
        ]

    vf_file = build_video_filter_body(preset_key, True)
    vf_pal = build_video_filter_body(preset_key, False)
    af_body = build_audio_filter_body(preset_key)
    cmd = ["ffmpeg", "-hide_banner"]
    filter_parts = []
    concat_labels = []
    input_index = 0

    def add_lavfi_av(v_expr, a_expr, duration, vtag, atag):
        nonlocal input_index
        cmd.extend(["-f", "lavfi", "-t", str(duration), "-i", v_expr])
        v_idx = input_index
        input_index += 1
        cmd.extend(["-f", "lavfi", "-t", str(duration), "-i", a_expr])
        a_idx = input_index
        input_index += 1
        filter_parts.append(f"[{v_idx}:v]{vf_pal}[{vtag}]")
        filter_parts.append(f"[{a_idx}:a]{af_body}[{atag}]")
        concat_labels.extend([f"[{vtag}]", f"[{atag}]"])

    def add_file_segment(path, vtag, atag):
        nonlocal input_index
        cmd.extend(["-i", path])
        idx = input_index
        input_index += 1
        filter_parts.append(f"[{idx}:v]{vf_file}[{vtag}]")
        if probe_has_audio(path):
            filter_parts.append(f"[{idx}:a]{af_body}[{atag}]")
        else:
            dur = probe_duration(path) or 5.0
            cmd.extend(["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"])
            silent_idx = input_index
            input_index += 1
            filter_parts.append(f"[{silent_idx}:a]{af_body}[{atag}]")
        concat_labels.extend([f"[{vtag}]", f"[{atag}]"])

    snow_v = (
        "nullsrc=size=720x576:rate=25,"
        "geq=lum='random(1)*255':cb=128:cr=128,format=yuv420p"
    )
    snow_a = "anoisesrc=color=white:amplitude=0.08:sample_rate=48000"
    blue_v = "color=c=0x001a8c:s=720x576:r=25,format=yuv420p"
    blue_a = "anullsrc=r=48000:cl=stereo"

    seg_i = 0
    if canal:
        add_lavfi_av(snow_v, snow_a, SNOW_DURATION, f"v{seg_i}", f"a{seg_i}")
        seg_i += 1
        add_lavfi_av(blue_v, blue_a, BLUE_DURATION, f"v{seg_i}", f"a{seg_i}")
        seg_i += 1
    if intro_path:
        add_file_segment(intro_path, f"v{seg_i}", f"a{seg_i}")
        seg_i += 1
    add_file_segment(input_file, f"v{seg_i}", f"a{seg_i}")
    seg_i += 1
    if canal:
        add_lavfi_av(blue_v, blue_a, BLUE_DURATION, f"v{seg_i}", f"a{seg_i}")
        seg_i += 1
        add_lavfi_av(snow_v, snow_a, SNOW_DURATION, f"v{seg_i}", f"a{seg_i}")
        seg_i += 1

    filter_parts.append(f"{''.join(concat_labels)}concat=n={seg_i}:v=1:a=1[outv][outa]")
    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-aspect", "4:3",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-y", output_file,
    ])
    return cmd


def run_ffmpeg_process(cmd, should_stop=None, on_progress=None):
    process = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
        creationflags=ffmpeg_creationflags(),
    )
    cancelled = False
    try:
        assert process.stdout is not None
        last_logged = None
        for line in process.stdout:
            if should_stop and should_stop():
                cancelled = True
                process.terminate()
                break
            line = line.strip()
            if "frame=" in line or "time=" in line:
                time_match = re.search(r"time=(\d+:\d+:\d+\.\d+)", line)
                if time_match:
                    stamp = time_match.group(1)
                    second_key = stamp.split(".")[0]
                    if second_key != last_logged:
                        last_logged = second_key
                        if on_progress:
                            on_progress(stamp, parse_ffmpeg_time(stamp))
        returncode = process.wait()
    except Exception:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        raise

    if cancelled or (should_stop and should_stop()):
        raise ConversionCancelled("Conversión cancelada")
    if returncode != 0:
        raise RuntimeError(f"FFmpeg falló con código {returncode}")
    return process


class SegmentedControl(tk.Frame):
    """Control segmentado estilo iOS/macOS."""

    def __init__(self, master, options, variable, command=None, **kwargs):
        super().__init__(master, bg=C["segment"], highlightthickness=0, **kwargs)
        self.variable = variable
        self.command = command
        self.buttons = {}
        inner = tk.Frame(self, bg=C["segment"])
        inner.pack(padx=3, pady=3)
        for key, label in options:
            btn = tk.Label(
                inner, text=label, font=(FONT, 10),
                padx=14, pady=6, cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=1)
            btn.bind("<Button-1>", lambda e, k=key: self._select(k))
            self.buttons[key] = btn
        self.variable.trace_add("write", lambda *_: self._refresh())
        self._refresh()

    def _select(self, key):
        self.variable.set(key)
        if self.command:
            self.command()

    def _refresh(self):
        current = self.variable.get()
        for key, btn in self.buttons.items():
            if key == current:
                btn.configure(bg=C["segment_on"], fg=C["text"], font=(FONT_DISPLAY, 10))
            else:
                btn.configure(bg=C["segment"], fg=C["secondary"], font=(FONT, 10))


class VHSConverter:
    def __init__(self, root, dnd_enabled=True):
        self.root = root
        self.dnd_enabled = dnd_enabled
        self.root.title("ST VHS")
        # Altura suficiente para cola + opciones + botones en pantallas 1080p
        self.root.geometry("860x900")
        self.root.minsize(780, 820)
        self.root.configure(bg=C["bg"])
        try:
            self.root.update_idletasks()
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            w, h = 860, min(900, sh - 80)
            x = max(0, (sw - w) // 2)
            y = max(0, (sh - h) // 4)
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        except tk.TclError:
            pass

        self.queue = []  # list of absolute paths
        self.processing = False
        self._alive = True
        self._cancel_requested = False
        self._ffmpeg_process = None
        self._item_duration = None

        self.preset_var = tk.StringVar(value=DEFAULT_PRESET)
        self.intro_mode_var = tk.StringVar(value="aleatoria")
        self.canal_var = tk.BooleanVar(value=True)
        self.intro_choice_var = tk.StringVar(value="")
        self.output_mode_var = tk.StringVar(value="same")  # same | custom
        self.output_dir_var = tk.StringVar(value="")
        self._intro_paths = {}
        self._icon_image = None

        ensure_intros_dir()
        self._set_app_icon()
        self._setup_styles()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.setup_ui()
        self.refresh_intro_list(silent=True)
        self._check_ffmpeg_quiet()

    def _set_app_icon(self):
        """Aplica el icono VHS a la ventana manteniendo viva la imagen Tk."""
        try:
            if os.path.isfile(ICON_ICO):
                self.root.iconbitmap(ICON_ICO)
        except tk.TclError:
            pass
        try:
            if os.path.isfile(ICON_PNG):
                self._icon_image = tk.PhotoImage(file=ICON_PNG)
                self.root.iconphoto(True, self._icon_image)
        except tk.TclError:
            self._icon_image = None

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Apple.Horizontal.TProgressbar",
            troughcolor=C["fill"],
            background=C["accent"],
            bordercolor=C["fill"],
            lightcolor=C["accent"],
            darkcolor=C["accent"],
            thickness=8,
        )
        style.configure(
            "Apple.Treeview",
            background=C["surface"],
            fieldbackground=C["surface"],
            foreground=C["text"],
            borderwidth=0,
            rowheight=32,
            font=(FONT, 11),
        )
        style.configure(
            "Apple.Treeview.Heading",
            background=C["surface"],
            foreground=C["secondary"],
            font=(FONT, 10),
            borderwidth=0,
        )
        style.map("Apple.Treeview", background=[("selected", "#E5F1FF")], foreground=[("selected", C["text"])])

    def setup_ui(self):
        shell = tk.Frame(self.root, bg=C["bg"])
        shell.pack(fill=tk.BOTH, expand=True, padx=28, pady=20)

        # Brand
        hero = tk.Frame(shell, bg=C["bg"])
        hero.pack(fill=tk.X, pady=(0, 14))
        if self._icon_image is not None:
            tk.Label(hero, image=self._icon_image, bg=C["bg"]).pack(side=tk.LEFT, padx=(0, 12))
        title_box = tk.Frame(hero, bg=C["bg"])
        title_box.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(
            title_box, text="ST VHS", font=(FONT_DISPLAY, 26),
            bg=C["bg"], fg=C["text"],
        ).pack(anchor=tk.W)
        tk.Label(
            title_box, text="Convierte capítulos a PAL 4:3 con ritual VHS español",
            font=(FONT, 11), bg=C["bg"], fg=C["secondary"],
        ).pack(anchor=tk.W)
        self.dnd_badge = tk.Label(
            hero,
            text="Arrastrar activo" if self.dnd_enabled else "Arrastrar no disponible",
            font=(FONT, 10),
            bg="#EAF4FF" if self.dnd_enabled else C["fill"],
            fg=C["accent"] if self.dnd_enabled else C["secondary"],
            padx=10,
            pady=5,
        )
        self.dnd_badge.pack(side=tk.RIGHT)

        # Queue card (no expand infinito: deja sitio a opciones + botones)
        card = tk.Frame(
            shell, bg=C["surface"],
            highlightbackground=C["border"], highlightthickness=1,
        )
        card.pack(fill=tk.X, expand=False)
        self.drop_card = card

        drop = tk.Frame(card, bg=C["surface"])
        drop.pack(fill=tk.X, padx=16, pady=(14, 6))
        hint = (
            "Arrastra videos aquí o pulsa Añadir"
            if self.dnd_enabled
            else "Pulsa Añadir para meter videos en la cola"
        )
        self.drop_hint = tk.Label(
            drop, text=hint,
            font=(FONT_DISPLAY, 12), bg=C["surface"], fg=C["text"],
            cursor="hand2",
        )
        self.drop_hint.pack(anchor=tk.W)
        self.drop_hint.bind("<Button-1>", lambda e: self.add_files())
        tk.Label(
            drop,
            text="MKV, MP4, AVI, MOV, M4V o WEBM. Puedes soltar varios archivos a la vez.",
            font=(FONT, 10),
            bg=C["surface"],
            fg=C["secondary"],
        ).pack(anchor=tk.W, pady=(2, 0))

        tree_wrap = tk.Frame(card, bg=C["surface"])
        tree_wrap.pack(fill=tk.X, padx=10, pady=2)
        cols = ("name", "status")
        self.tree = ttk.Treeview(
            tree_wrap, columns=cols, show="headings",
            style="Apple.Treeview", height=5,
        )
        self.tree.heading("name", text="Archivo")
        self.tree.heading("status", text="Estado")
        self.tree.column("name", width=520, anchor=tk.W)
        self.tree.column("status", width=120, anchor=tk.E)
        scroll = ttk.Scrollbar(tree_wrap, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side=tk.LEFT, fill=tk.X, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        actions = tk.Frame(card, bg=C["surface"])
        actions.pack(fill=tk.X, padx=14, pady=(6, 12))
        self._link_btn(actions, "Añadir", self.add_files).pack(side=tk.LEFT, padx=(0, 14))
        self._link_btn(actions, "Quitar", self.remove_selected).pack(side=tk.LEFT, padx=(0, 14))
        self._link_btn(actions, "Vaciar", self.clear_queue).pack(side=tk.LEFT)
        self.queue_count_lbl = tk.Label(
            actions,
            text="0 archivos",
            font=(FONT, 10),
            bg=C["surface"],
            fg=C["secondary"],
        )
        self.queue_count_lbl.pack(side=tk.RIGHT)

        self._register_dnd_targets()

        # Options (siempre visibles bajo la cola)
        opts = tk.Frame(
            shell, bg=C["surface"],
            highlightbackground=C["border"], highlightthickness=1,
        )
        opts.pack(fill=tk.X, pady=(14, 0))
        opts_inner = tk.Frame(opts, bg=C["surface"])
        opts_inner.pack(fill=tk.X, padx=16, pady=14)

        self._row_label(opts_inner, "Preset").pack(anchor=tk.W)
        SegmentedControl(
            opts_inner,
            [(k, PRESETS[k]["label"]) for k in ("suave", "clasico", "machacado")],
            self.preset_var,
        ).pack(anchor=tk.W, pady=(4, 10))

        self._row_label(opts_inner, "Intro").pack(anchor=tk.W)
        intro_row = tk.Frame(opts_inner, bg=C["surface"])
        intro_row.pack(anchor=tk.W, fill=tk.X, pady=(4, 4))
        SegmentedControl(
            intro_row,
            [("ninguna", "Ninguna"), ("aleatoria", "Aleatoria"), ("fija", "Fija")],
            self.intro_mode_var,
            command=self.on_intro_mode_change,
        ).pack(side=tk.LEFT)
        self.intro_combo = ttk.Combobox(
            intro_row, textvariable=self.intro_choice_var,
            state="disabled", width=26, font=(FONT, 10),
        )
        self.intro_combo.pack(side=tk.LEFT, padx=(10, 0))
        self._link_btn(intro_row, "Actualizar", lambda: self.refresh_intro_list()).pack(
            side=tk.LEFT, padx=8
        )

        canal_row = tk.Frame(opts_inner, bg=C["surface"])
        canal_row.pack(anchor=tk.W, pady=(6, 8))
        tk.Checkbutton(
            canal_row,
            text="Ritual de canal (nieve + azul)",
            variable=self.canal_var,
            font=(FONT, 11), bg=C["surface"], fg=C["text"],
            activebackground=C["surface"], activeforeground=C["text"],
            selectcolor=C["surface"], highlightthickness=0,
        ).pack(side=tk.LEFT)

        self._row_label(opts_inner, "Salida").pack(anchor=tk.W)
        out_row = tk.Frame(opts_inner, bg=C["surface"])
        out_row.pack(anchor=tk.W, fill=tk.X, pady=(4, 0))
        SegmentedControl(
            out_row,
            [("same", "Junto al original"), ("custom", "Carpeta…")],
            self.output_mode_var,
            command=self.on_output_mode_change,
        ).pack(side=tk.LEFT)
        self.out_path_lbl = tk.Label(
            out_row, text="", font=(FONT, 10), bg=C["surface"], fg=C["secondary"],
        )
        self.out_path_lbl.pack(side=tk.LEFT, padx=10)
        self.out_browse_btn = self._link_btn(out_row, "Elegir", self.choose_output_dir)

        # Progress + primary actions (siempre visibles al final)
        footer = tk.Frame(shell, bg=C["bg"])
        footer.pack(fill=tk.X, pady=(16, 0))

        self.status_lbl = tk.Label(
            footer, text="Listo", font=(FONT, 11), bg=C["bg"], fg=C["secondary"],
        )
        self.status_lbl.pack(anchor=tk.W, pady=(0, 6))

        self.progress = ttk.Progressbar(
            footer, style="Apple.Horizontal.TProgressbar",
            mode="determinate", maximum=100,
        )
        self.progress.pack(fill=tk.X, pady=(0, 12))

        btn_row = tk.Frame(footer, bg=C["bg"])
        btn_row.pack(fill=tk.X)

        self.convert_btn = tk.Button(
            btn_row, text="Convertir", font=(FONT_DISPLAY, 12),
            bg=C["accent"], fg="white", activebackground=C["accent_press"],
            activeforeground="white", relief=tk.FLAT, bd=0,
            padx=28, pady=10, cursor="hand2",
            state=tk.DISABLED, command=self.start_conversion,
        )
        self.convert_btn.pack(side=tk.LEFT)

        self.cancel_btn = tk.Button(
            btn_row, text="Cancelar", font=(FONT, 12),
            bg=C["fill"], fg=C["text"], activebackground=C["border"],
            activeforeground=C["text"], relief=tk.FLAT, bd=0,
            padx=22, pady=10, cursor="hand2",
            state=tk.DISABLED, command=self.cancel_conversion,
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=(10, 0))

        self.on_output_mode_change()
        self.on_intro_mode_change()

    def _register_dnd_targets(self):
        """Registra drag & drop en raíz, tarjeta, hint y lista."""
        if not self.dnd_enabled:
            return
        try:
            from tkinterdnd2 import DND_FILES
        except ImportError:
            self.dnd_enabled = False
            self.drop_hint.config(text="Pulsa Añadir para meter videos en la cola")
            self.dnd_badge.config(text="Arrastrar no disponible", bg=C["fill"], fg=C["secondary"])
            return

        targets = [self.root, self.drop_card, self.drop_hint, self.tree]
        for widget in targets:
            try:
                widget.drop_target_register(DND_FILES)
                widget.dnd_bind("<<Drop>>", self.on_drop)
            except Exception:
                pass

    def _row_label(self, parent, text):
        return tk.Label(
            parent,
            text=text,
            font=(FONT_DISPLAY, 11),
            bg=parent.cget("bg"),
            fg=C["text"],
        )

    def _link_btn(self, parent, text, command):
        btn = tk.Label(
            parent, text=text, font=(FONT, 11), bg=parent.cget("bg"),
            fg=C["accent"], cursor="hand2",
        )
        btn.bind("<Button-1>", lambda e: command())
        return btn

    def _check_ffmpeg_quiet(self):
        ok, _ = check_ffmpeg_available()
        if not ok:
            messagebox.showerror(
                "FFmpeg no encontrado",
                "Instala FFmpeg y añádelo al PATH del sistema.\n\n"
                "https://ffmpeg.org/download.html",
            )
            self.status_lbl.config(text="FFmpeg no disponible", fg=C["danger"])

    def refresh_intro_list(self, silent=False):
        files = list_intro_files()
        names = [os.path.basename(p) for p in files]
        self._intro_paths = {os.path.basename(p): p for p in files}
        self.intro_combo["values"] = names
        if names and not self.intro_choice_var.get():
            self.intro_choice_var.set(names[0])
        elif self.intro_choice_var.get() not in names:
            self.intro_choice_var.set(names[0] if names else "")
        self.on_intro_mode_change()
        if not silent:
            self.status_lbl.config(
                text=f"{len(files)} intro(s) en intros/" if files else "Sin intros en intros/",
                fg=C["secondary"],
            )

    def on_intro_mode_change(self):
        if self.intro_mode_var.get() == "fija" and self.intro_combo["values"]:
            self.intro_combo.config(state="readonly")
        else:
            self.intro_combo.config(state="disabled")

    def on_output_mode_change(self):
        if self.output_mode_var.get() == "custom":
            path = self.output_dir_var.get() or "Sin carpeta"
            self.out_path_lbl.config(text=path)
            self.out_browse_btn.pack(side=tk.LEFT)
            if not self.output_dir_var.get():
                self.choose_output_dir()
        else:
            self.out_path_lbl.config(text="")
            self.out_browse_btn.pack_forget()

    def choose_output_dir(self):
        path = filedialog.askdirectory(title="Carpeta de salida")
        if path:
            self.output_dir_var.set(path)
            self.output_mode_var.set("custom")
            self.out_path_lbl.config(text=path)
            self.out_browse_btn.pack(side=tk.LEFT)

    def add_files(self):
        if self.processing:
            return
        files = filedialog.askopenfilenames(
            title="Añadir videos",
            filetypes=[
                ("Video", "*.mkv *.mp4 *.avi *.mov *.m4v *.webm"),
                ("Todos", "*.*"),
            ],
        )
        for f in files:
            self._enqueue(f)

    def on_drop(self, event):
        if self.processing:
            return
        raw = (event.data or "").replace("\r", "\n")
        # tkinterdnd2 en Windows: {C:\ruta con espacios\a.mkv} C:\otra.mkv
        try:
            items = self.root.tk.splitlist(raw)
        except tk.TclError:
            items = [p for p in raw.replace("{", "").replace("}", "\n").split("\n") if p.strip()]
        added = 0
        for item in items:
            path = item.strip().strip("{}").strip('"').strip()
            if path:
                before = len(self.queue)
                self._enqueue(path)
                if len(self.queue) > before:
                    added += 1
        if added:
            self.status_lbl.config(text=f"+{added} · {len(self.queue)} en cola", fg=C["secondary"])

    def _enqueue(self, filepath):
        if not os.path.isfile(filepath):
            return
        ext = os.path.splitext(filepath)[1].lower()
        if ext not in VIDEO_EXTENSIONS:
            messagebox.showwarning(
                "Formato",
                f"Se omite {os.path.basename(filepath)} (extensión no soportada).",
            )
            return
        path = os.path.abspath(filepath)
        if path in self.queue:
            return
        self.queue.append(path)
        self.tree.insert("", tk.END, iid=path, values=(os.path.basename(path), "En cola"))
        self._update_convert_enabled()
        self.status_lbl.config(text=f"{len(self.queue)} en cola", fg=C["secondary"])

    def remove_selected(self):
        if self.processing:
            return
        for iid in self.tree.selection():
            if iid in self.queue:
                self.queue.remove(iid)
            self.tree.delete(iid)
        self._update_convert_enabled()
        self.status_lbl.config(text=f"{len(self.queue)} en cola", fg=C["secondary"])

    def clear_queue(self):
        if self.processing:
            return
        self.queue.clear()
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        self._update_convert_enabled()
        self.status_lbl.config(text="Cola vacía", fg=C["secondary"])

    def _update_convert_enabled(self):
        state = tk.NORMAL if self.queue and not self.processing else tk.DISABLED
        self.convert_btn.config(state=state)
        if hasattr(self, "queue_count_lbl"):
            n = len(self.queue)
            self.queue_count_lbl.config(text=f"{n} archivo{'s' if n != 1 else ''}")

    def _set_row_status(self, path, status):
        def _upd():
            if self.tree.exists(path):
                self.tree.set(path, "status", status)
        self.ui_call(_upd)

    def on_close(self):
        self._alive = False
        self._cancel_requested = True
        proc = self._ffmpeg_process
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
            except OSError:
                pass
        self.root.destroy()

    def cancel_conversion(self):
        if not self.processing:
            return
        self._cancel_requested = True
        self.ui_call(lambda: self.status_lbl.config(text="Cancelando…", fg=C["secondary"]))
        self.ui_call(lambda: self.cancel_btn.config(state=tk.DISABLED))
        proc = self._ffmpeg_process
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
            except OSError:
                pass

    def ui_call(self, func, *args, **kwargs):
        if not self._alive:
            return

        def _run():
            if not self._alive:
                return
            try:
                func(*args, **kwargs)
            except tk.TclError:
                pass

        if threading.current_thread() is threading.main_thread():
            _run()
        else:
            try:
                self.root.after(0, _run)
            except tk.TclError:
                pass

    def set_progress_ui(self, percent, label_text):
        def _update():
            self.progress["value"] = max(0, min(100, percent))
            self.status_lbl.config(text=label_text, fg=C["secondary"])
        self.ui_call(_update)

    def _selected_intro_path(self):
        mode = self.intro_mode_var.get()
        fixed = None
        if mode == "fija":
            fixed = self._intro_paths.get(self.intro_choice_var.get())
        return resolve_intro_path(mode, fixed_path=fixed)

    def _output_dir(self):
        if self.output_mode_var.get() == "custom" and self.output_dir_var.get():
            return self.output_dir_var.get()
        return None

    def start_conversion(self):
        if self.processing or not self.queue:
            return

        mode = self.intro_mode_var.get()
        if mode in ("aleatoria", "fija") and not list_intro_files():
            messagebox.showwarning(
                "Sin intros",
                "No hay videos en intros/.\nAñade archivos o elige Intro → Ninguna.",
            )
            return
        if self.output_mode_var.get() == "custom" and not self.output_dir_var.get():
            messagebox.showwarning("Salida", "Elige una carpeta de salida.")
            return

        # Confirmar sobrescrituras
        out_dir = self._output_dir()
        conflicts = [
            p for p in self.queue
            if os.path.exists(build_output_path(p, out_dir))
        ]
        if conflicts:
            names = "\n".join(os.path.basename(build_output_path(p, out_dir)) for p in conflicts[:8])
            more = "" if len(conflicts) <= 8 else f"\n… y {len(conflicts) - 8} más"
            if not messagebox.askyesno(
                "Sobrescribir",
                f"Ya existen {len(conflicts)} salida(s):\n\n{names}{more}\n\n¿Sobrescribir?",
            ):
                return

        self._cancel_requested = False
        self.processing = True
        self.convert_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.progress["value"] = 0
        self.status_lbl.config(text="Iniciando…", fg=C["secondary"])
        threading.Thread(target=self.convert_queue, daemon=True).start()

    def convert_queue(self):
        preset_key = self.preset_var.get() or DEFAULT_PRESET
        canal = bool(self.canal_var.get())
        out_dir = self._output_dir()
        paths = list(self.queue)
        done = 0
        errors = []

        try:
            for index, input_file in enumerate(paths, start=1):
                if not self._alive:
                    return
                if self._cancel_requested:
                    raise ConversionCancelled()

                mode = self.intro_mode_var.get()
                fixed = self._intro_paths.get(self.intro_choice_var.get()) if mode == "fija" else None
                intro_path = resolve_intro_path(mode, fixed_path=fixed)

                output_file = build_output_path(input_file, out_dir)
                self._set_row_status(input_file, "Convirtiendo…")
                self._item_duration = estimate_total_duration(
                    probe_duration(input_file), intro_path=intro_path, canal=canal,
                )

                prefix = f"{index}/{len(paths)} · {os.path.basename(input_file)}"
                self.set_progress_ui(0, f"{prefix} · 0%")

                cmd = build_ffmpeg_cmd(
                    input_file, output_file,
                    preset_key=preset_key, intro_path=intro_path, canal=canal,
                )
                try:
                    self.run_ffmpeg(cmd, status_prefix=prefix)
                except ConversionCancelled:
                    self._set_row_status(input_file, "Cancelado")
                    if os.path.isfile(output_file):
                        try:
                            os.remove(output_file)
                        except OSError:
                            pass
                    raise
                except Exception as exc:
                    self._set_row_status(input_file, "Error")
                    errors.append(f"{os.path.basename(input_file)}: {exc}")
                    continue

                if not os.path.isfile(output_file) or os.path.getsize(output_file) == 0:
                    self._set_row_status(input_file, "Error")
                    errors.append(f"{os.path.basename(input_file)}: salida inválida")
                    continue

                self._set_row_status(input_file, "Listo")
                done += 1

            if self._cancel_requested:
                raise ConversionCancelled()

            self.set_progress_ui(100, f"Completado · {done}/{len(paths)}")
            msg = f"Convertidos: {done} de {len(paths)}."
            if errors:
                msg += "\n\nErrores:\n" + "\n".join(errors[:6])
            self.ui_call(lambda m=msg: messagebox.showinfo("ST VHS", m))

        except ConversionCancelled:
            self.set_progress_ui(0, "Cancelado")
        except Exception as e:
            err = str(e)
            self.set_progress_ui(0, "Error")
            if self._alive:
                self.ui_call(lambda m=err: messagebox.showerror("Error", m))
        finally:
            self.processing = False
            self._ffmpeg_process = None
            self._cancel_requested = False

            def _reset():
                self.cancel_btn.config(state=tk.DISABLED)
                self._update_convert_enabled()
            self.ui_call(_reset)

    def run_ffmpeg(self, cmd, status_prefix=""):
        duration = self._item_duration

        def should_stop():
            return (not self._alive) or self._cancel_requested

        def on_progress(stamp, seconds):
            if duration and seconds is not None and duration > 0:
                pct = min(99.0, (seconds / duration) * 100.0)
                label = f"{status_prefix} · {format_seconds(seconds)} / {format_seconds(duration)} · {pct:.0f}%"
                self.set_progress_ui(pct, label)
            else:
                self.set_progress_ui(0, f"{status_prefix} · {stamp}")

        process = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
            creationflags=ffmpeg_creationflags(),
        )
        self._ffmpeg_process = process
        try:
            assert process.stdout is not None
            last_logged = None
            for line in process.stdout:
                if should_stop():
                    process.terminate()
                    break
                line = line.strip()
                if "frame=" in line or "time=" in line:
                    time_match = re.search(r"time=(\d+:\d+:\d+\.\d+)", line)
                    if time_match:
                        stamp = time_match.group(1)
                        second_key = stamp.split(".")[0]
                        if second_key != last_logged:
                            last_logged = second_key
                            on_progress(stamp, parse_ffmpeg_time(stamp))
            returncode = process.wait()
        except Exception:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
            raise
        finally:
            if self._ffmpeg_process is process:
                self._ffmpeg_process = None

        if should_stop():
            raise ConversionCancelled()
        if returncode != 0:
            raise RuntimeError(f"FFmpeg falló con código {returncode}")


def convert_cli(input_file, preset_key=DEFAULT_PRESET, intro_mode="ninguna",
                intro_file=None, canal=True, output_dir=None):
    if not os.path.isfile(input_file):
        print(f"ERROR: no existe el archivo: {input_file}", file=sys.stderr)
        return 1
    if os.path.splitext(input_file)[1].lower() not in VIDEO_EXTENSIONS:
        print("ERROR: extensión no soportada", file=sys.stderr)
        return 1
    if preset_key not in PRESETS:
        print("ERROR: preset desconocido", file=sys.stderr)
        return 1
    ok, version = check_ffmpeg_available()
    if not ok:
        print("ERROR: FFmpeg no disponible", file=sys.stderr)
        return 1
    print(version or "FFmpeg OK")

    ensure_intros_dir()
    if intro_file:
        if not os.path.isfile(intro_file):
            print(f"ERROR: intro no encontrada: {intro_file}", file=sys.stderr)
            return 1
        intro_path = intro_file
    else:
        intro_path = resolve_intro_path(intro_mode)

    output_file = build_output_path(input_file, output_dir)
    total = estimate_total_duration(probe_duration(input_file), intro_path, canal)
    print(f"Entrada: {input_file}")
    print(f"Salida:  {output_file}")
    print(f"Preset:  {PRESETS[preset_key]['label']}")
    print(f"Canal:   {'sí' if canal else 'no'}")
    print(f"Intro:   {os.path.basename(intro_path) if intro_path else 'ninguna'}")
    if total:
        print(f"Duración ≈ {format_seconds(total)}")

    cmd = build_ffmpeg_cmd(input_file, output_file, preset_key, intro_path, canal)

    def on_progress(stamp, seconds):
        if total and seconds is not None and total > 0:
            pct = min(99.0, (seconds / total) * 100.0)
            print(f"  {stamp} ({pct:.0f}%)", flush=True)
        else:
            print(f"  {stamp}", flush=True)

    try:
        run_ffmpeg_process(cmd, on_progress=on_progress)
    except ConversionCancelled:
        print("CANCELADO", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not os.path.isfile(output_file) or os.path.getsize(output_file) == 0:
        print("ERROR: salida inválida", file=sys.stderr)
        return 1
    print(f"OK: {output_file}")
    return 0


def launch_gui():
    dnd_enabled = False
    try:
        from tkinterdnd2 import TkinterDnD

        root = TkinterDnD.Tk()
        dnd_enabled = True
    except ImportError:
        root = tk.Tk()
        # Sin tkinterdnd2 solo funciona «Añadir»
        messagebox.showwarning(
            "ST VHS",
            "No está instalado tkinterdnd2.\n"
            "Puedes añadir archivos con el botón Añadir.\n\n"
            "Para arrastrar y soltar:\n"
            "pip install -r requirements.txt",
        )

    VHSConverter(root, dnd_enabled=dnd_enabled)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description="ST VHS — GUI o CLI")
    parser.add_argument("input", nargs="?", help="Archivo (omite para GUI)")
    parser.add_argument("--test", metavar="FILE", help="Alias CLI")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), default=DEFAULT_PRESET)
    parser.add_argument("--intro", choices=list(INTRO_MODES), default="ninguna")
    parser.add_argument("--intro-file", metavar="PATH")
    parser.add_argument("--output-dir", metavar="DIR", help="Carpeta de salida")
    canal_group = parser.add_mutually_exclusive_group()
    canal_group.add_argument("--canal", dest="canal", action="store_true")
    canal_group.add_argument("--no-canal", dest="canal", action="store_false")
    parser.set_defaults(canal=True)
    args = parser.parse_args()

    input_file = args.test or args.input
    if input_file:
        intro_mode = args.intro
        if args.intro_file:
            intro_mode = "fija"
        sys.exit(convert_cli(
            input_file, preset_key=args.preset, intro_mode=intro_mode,
            intro_file=args.intro_file, canal=args.canal, output_dir=args.output_dir,
        ))
    launch_gui()


if __name__ == "__main__":
    main()
