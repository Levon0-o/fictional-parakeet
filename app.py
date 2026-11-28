from __future__ import annotations

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from PIL import Image, ImageOps, ImageTk

from scanner import scan_image

BG = "#0b1018"
PANEL = "#131d2a"
PANEL_ALT = "#1a2939"
BORDER = "#26384b"
TEXT = "#eaf1f8"
MUTED = "#91a4b8"
ACCENT = "#6ee7bd"
BLUE = "#8ab4ff"
RED = "#ff8585"


class GeoHelper(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GeoHelper | Screenshot Intelligence")
        self.geometry("1240x820")
        self.minsize(1000, 700)
        self.configure(bg=BG)
        self.image_path: Path | None = None
        self.preview_ref = None
        self.mode = tk.StringVar(value="deep")
        self.busy = False
        self._styles()
        self._build()

    def _styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Geo.TCombobox", fieldbackground=PANEL_ALT, background=PANEL_ALT,
            foreground=TEXT, arrowcolor=ACCENT, bordercolor=BORDER,
            padding=8
        )
        style.map("Geo.TCombobox", fieldbackground=[("readonly", PANEL_ALT)],
                  foreground=[("readonly", TEXT)])
        style.configure("Geo.Horizontal.TProgressbar",
                        troughcolor=PANEL_ALT, background=ACCENT,
                        bordercolor=PANEL_ALT, lightcolor=ACCENT,
                        darkcolor=ACCENT)

    def _label(self, parent, value, color=MUTED, size=9, bold=True):
        return tk.Label(parent, text=value, bg=parent.cget("bg"), fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    def _button(self, parent, value, command, primary=False):
        return tk.Button(
            parent, text=value, command=command,
            bg=ACCENT if primary else PANEL_ALT,
            fg="#07140f" if primary else TEXT,
            activebackground="#9af2d2" if primary else "#263b50",
            activeforeground="#07140f" if primary else TEXT,
            relief="flat", bd=0, padx=17, pady=11,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        )

    def _build(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(25, 18))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        tk.Label(brand, text="GEO", bg=BG, fg=TEXT,
                 font=("Segoe UI", 27, "bold")).pack(side="left")
        tk.Label(brand, text="HELPER", bg=BG, fg=ACCENT,
                 font=("Segoe UI", 27, "bold")).pack(side="left")
        tk.Label(header, text="SCREENSHOT INTELLIGENCE  /  LOCAL AI",
                 bg=BG, fg=MUTED, font=("Consolas", 9, "bold")).pack(
                     side="left", padx=22, pady=(12, 0))
        self._label(header, "BUILD  0.2.0", ACCENT, 8).pack(side="right", pady=14)

        toolbar = tk.Frame(self, bg=PANEL, highlightbackground=BORDER,
                           highlightthickness=1)
        toolbar.pack(fill="x", padx=30)
        self._button(toolbar, "＋  LOAD SCREENSHOT", self.upload, True).pack(
            side="left", padx=14, pady=13)
        self._label(toolbar, "ANALYSIS MODE", MUTED, 8).pack(
            side="left", padx=(15, 8))
        modes = ttk.Combobox(
            toolbar, textvariable=self.mode, state="readonly",
            values=("quick", "region", "clues", "deep"),
            width=12, style="Geo.TCombobox"
        )
        modes.pack(side="left", pady=12)
        self.run_button = self._button(toolbar, "RUN ANALYSIS  →", self.analyse)
        self.run_button.pack(side="right", padx=14, pady=13)

        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=30, pady=18)
        main.grid_columnconfigure(0, weight=7, uniform="columns")
        main.grid_columnconfigure(1, weight=5, uniform="columns")
        main.grid_rowconfigure(0, weight=1)

        source = tk.Frame(main, bg=PANEL, highlightbackground=BORDER,
                          highlightthickness=1)
        source.grid(row=0, column=0, sticky="nsew", padx=(0, 9))
        results = tk.Frame(main, bg=PANEL, highlightbackground=BORDER,
                           highlightthickness=1)
        results.grid(row=0, column=1, sticky="nsew", padx=(9, 0))

        source_head = tk.Frame(source, bg=PANEL)
        source_head.pack(fill="x", padx=18, pady=(17, 12))
        self._label(source_head, "01  /  SOURCE FRAME", TEXT, 10).pack(side="left")
        self.image_meta = self._label(source_head, "NO IMAGE", MUTED, 8)
        self.image_meta.pack(side="right")

        self.preview = tk.Label(
            source, text="NO SCREENSHOT LOADED\n\nUse LOAD SCREENSHOT above to choose an image.",
            bg="#080d14", fg=MUTED, font=("Consolas", 11),
            justify="center", bd=0
        )
        self.preview.pack(fill="both", expand=True, padx=17, pady=(0, 14))
        self.file_name = self._label(source, "SUPPORTED  PNG  ·  JPG  ·  WEBP  ·  BMP")
        self.file_name.pack(anchor="w", padx=18, pady=(0, 16))

        result_head = tk.Frame(results, bg=PANEL)
        result_head.pack(fill="x", padx=18, pady=(17, 8))
        self._label(result_head, "02  /  SCAN RESULTS", TEXT, 10).pack(side="left")
        self.status = self._label(result_head, "●  IDLE", ACCENT, 8)
        self.status.pack(side="right")

        self.progress = ttk.Progressbar(
            results, mode="indeterminate", style="Geo.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x", padx=18, pady=(0, 14))

        self._label(results, "COUNTRY CANDIDATES", MUTED, 8).pack(
            anchor="w", padx=18, pady=(3, 7))
        self.candidates = tk.Frame(results, bg=PANEL)
        self.candidates.pack(fill="x", padx=18)
        self._empty_candidate_rows()

        self.region_card = tk.Frame(results, bg=PANEL_ALT)
        self.region_card.pack(fill="x", padx=18, pady=(15, 13))
        self._label(self.region_card, "BROAD REGION ESTIMATE", MUTED, 8).pack(
            anchor="w", padx=12, pady=(10, 3))
        self.region_value = tk.Label(
            self.region_card, text="—", bg=PANEL_ALT, fg=TEXT,
            font=("Segoe UI", 19, "bold")
        )
        self.region_value.pack(anchor="w", padx=12, pady=(0, 10))

        self._label(results, "VISIBLE TEXT / CLUES", MUTED, 8).pack(
            anchor="w", padx=18, pady=(2, 6))
        self.output = tk.Text(
            results, bg="#080d14", fg=TEXT, insertbackground=TEXT,
            relief="flat", bd=0, wrap="word", font=("Consolas", 9),
            padx=12, pady=11, height=10
        )
        self.output.pack(fill="both", expand=True, padx=18, pady=(0, 17))
        self._set_text(
            "Load a screenshot and run a scan.\n\n"
            "Quick: country candidates.\n"
            "Region: country + broad directional estimate.\n"
            "Clues: OCR text extraction.\n"
            "Deep: AI ranking + OCR + image checks."
        )

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=30, pady=(0, 17))
        tk.Label(footer, text="POST-ROUND ANALYSIS  •  NO LIVE TELEMETRY",
                 bg=BG, fg=MUTED, font=("Consolas", 8)).pack(side="left")
        tk.Label(footer, text="AI SCORES ARE RELATIVE, NOT GUARANTEES",
                 bg=BG, fg=MUTED, font=("Consolas", 8)).pack(side="right")

    def _empty_candidate_rows(self):
        for widget in self.candidates.winfo_children():
            widget.destroy()
        for index in range(3):
            row = tk.Frame(self.candidates, bg=PANEL)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=f"{index + 1:02}", bg=PANEL, fg=MUTED,
                     font=("Consolas", 9)).pack(side="left")
            tk.Label(row, text="Awaiting analysis", bg=PANEL, fg=MUTED,
                     font=("Segoe UI", 9)).pack(side="left", padx=12)
            tk.Label(row, text="—", bg=PANEL, fg=MUTED,
                     font=("Consolas", 9)).pack(side="right")

    def _set_text(self, value: str):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", value)
        self.output.configure(state="disabled")

    def upload(self):
        selected = filedialog.askopenfilename(
            title="Select a screenshot",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp *.bmp")]
        )
        if not selected:
            return
        self.image_path = Path(selected)
        try:
            image = Image.open(self.image_path)
            image = ImageOps.exif_transpose(image).convert("RGB")
            original_size = image.size
            image.thumbnail((900, 650))
            self.preview_ref = ImageTk.PhotoImage(image)
            self.preview.configure(image=self.preview_ref, text="")
            self.file_name.configure(text=self.image_path.name)
            self.image_meta.configure(text=f"{original_size[0]} × {original_size[1]}")
            self.status.configure(text="●  IMAGE READY", fg=ACCENT)
            self._set_text("Screenshot loaded. Select a mode and run analysis.")
            self._empty_candidate_rows()
            self.region_value.configure(text="—")
        except Exception as exc:
            messagebox.showerror("Could not open image", str(exc))

    def analyse(self):
        if self.busy:
            return
        if not self.image_path:
            messagebox.showinfo("No screenshot", "Load a screenshot first.")
            return

        self.busy = True
        self.run_button.configure(state="disabled", text="ANALYSING…")
        self.status.configure(text="●  WORKING", fg=BLUE)
        self.progress.start(12)
        self._set_text(
            "Analysis is running.\n\nOn the first AI scan, StreetCLIP must "
            "download its model files (about 1.7 GB). This is a one-time setup "
            "for the local model cache. The window may take a little while."
        )
        selected_path = self.image_path
        selected_mode = self.mode.get()
        threading.Thread(target=self._worker, args=(selected_path, selected_mode), daemon=True).start()

    def _worker(self, selected_path, selected_mode):
        try:
            result = scan_image(selected_path, selected_mode)
            self.after(0, lambda: self._show_result(result))
        except Exception as exc:
            self.after(0, lambda error=str(exc): self._show_error(error))

    def _show_result(self, result):
        self.busy = False
        self.progress.stop()
        self.run_button.configure(state="normal", text="RUN ANALYSIS  →")
        self.status.configure(text="●  COMPLETE", fg=ACCENT)

        for widget in self.candidates.winfo_children():
            widget.destroy()
        if result.countries:
            for index, candidate in enumerate(result.countries[:5], start=1):
                row = tk.Frame(self.candidates, bg=PANEL)
                row.pack(fill="x", pady=3)
                tk.Label(row, text=f"{index:02}", bg=PANEL, fg=MUTED,
                         font=("Consolas", 9)).pack(side="left")
                tk.Label(row, text=candidate.name, bg=PANEL, fg=TEXT,
                         font=("Segoe UI", 9, "bold")).pack(side="left", padx=12)
                tk.Label(row, text=f"{candidate.score * 100:.1f} score",
                         bg=PANEL, fg=ACCENT if index == 1 else MUTED,
                         font=("Consolas", 8)).pack(side="right")
        else:
            tk.Label(self.candidates, text="AI country scan not run in this mode.",
                     bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")

        if result.region:
            self.region_value.configure(
                text=f"{result.region.name}  ·  {result.region.score * 100:.1f} score"
            )
        else:
            self.region_value.configure(text="Not included in this mode")

        lines = [
            f"MODE: {self.mode.get().upper()}",
            f"IMAGE: {result.image_size[0]} × {result.image_size[1]}",
            f"AI DEVICE: {result.device}",
            "",
            "NOTES",
            *[f"• {note}" for note in result.notes],
            "",
            "OCR TEXT",
            result.ocr_text or "(No text extracted in this mode.)",
        ]
        self._set_text("\n".join(lines))

    def _show_error(self, error):
        self.busy = False
        self.progress.stop()
        self.run_button.configure(state="normal", text="RUN ANALYSIS  →")
        self.status.configure(text="●  SCAN FAILED", fg=RED)
        self._set_text(
            "The scan could not finish.\n\n"
            f"{error}\n\n"
            "Check the installation instructions in README.md."
        )
        messagebox.showerror("GeoHelper scan failed", error)


if __name__ == "__main__":
    GeoHelper().mainloop()
