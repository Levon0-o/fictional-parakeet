from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from PIL import Image, ImageTk, ImageOps

from scanner import scan_image


BG = "#10151d"
PANEL = "#192230"
PANEL_2 = "#202c3b"
TEXT = "#edf2f7"
MUTED = "#9eacbd"
ACCENT = "#70d6b3"
FONT = ("Segoe UI", 10)


class GeoHelper(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("GEOHELPER  /  Screenshot Lab")
        self.geometry("1120x760")
        self.minsize(900, 640)
        self.configure(bg=BG)
        self.image_path: Path | None = None
        self.preview_ref = None
        self.mode = tk.StringVar(value="deep")
        self._style()
        self._build()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=PANEL_2, background=PANEL_2,
                        foreground=TEXT, arrowcolor=TEXT, bordercolor=PANEL_2)
        style.map("TCombobox", fieldbackground=[("readonly", PANEL_2)],
                  foreground=[("readonly", TEXT)])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL_2,
                        foreground=TEXT, font=("Segoe UI", 9, "bold"))

    def _build(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 16))
        tk.Label(header, text="GEOHELPER", bg=BG, fg=TEXT,
                 font=("Segoe UI", 23, "bold")).pack(side="left")
        tk.Label(header, text="SCREENSHOT ANALYSIS  /  OFFLINE MODE",
                 bg=BG, fg=ACCENT, font=("Consolas", 9, "bold")).pack(
                     side="left", padx=18, pady=(9, 0))

        controls = tk.Frame(self, bg=PANEL, padx=16, pady=14)
        controls.pack(fill="x", padx=28)
        self.upload_btn = tk.Button(
            controls, text="＋  UPLOAD SCREENSHOT", command=self.upload,
            bg=ACCENT, fg="#0b1714", activebackground="#8be7c7",
            relief="flat", font=("Segoe UI", 10, "bold"), padx=16, pady=10,
            cursor="hand2")
        self.upload_btn.pack(side="left")
        tk.Label(controls, text="SCAN MODE", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(22, 8))
        mode_box = ttk.Combobox(
            controls, textvariable=self.mode, state="readonly", width=13,
            values=("quick", "region", "clues", "deep"))
        mode_box.pack(side="left")
        tk.Button(controls, text="ANALYSE  →", command=self.analyse,
                  bg=PANEL_2, fg=TEXT, activebackground="#2b3a4d",
                  relief="flat", font=("Segoe UI", 10, "bold"),
                  padx=18, pady=10, cursor="hand2").pack(side="right")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=18)
        left = tk.Frame(body, bg=PANEL, padx=14, pady=14)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = tk.Frame(body, bg=PANEL, padx=16, pady=14, width=390)
        right.pack(side="right", fill="both")
        right.pack_propagate(False)

        tk.Label(left, text="SOURCE IMAGE", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.preview = tk.Label(left, text="No screenshot loaded\n\nUpload a round screenshot to begin",
                                bg="#0d1219", fg=MUTED,
                                font=("Segoe UI", 12), justify="center")
        self.preview.pack(fill="both", expand=True, pady=(12, 8))
        self.file_label = tk.Label(left, text="SUPPORTED: PNG  /  JPG  /  WEBP",
                                   bg=PANEL, fg=MUTED, font=("Consolas", 8))
        self.file_label.pack(anchor="w")

        tk.Label(right, text="ANALYSIS OUTPUT", bg=PANEL, fg=TEXT,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.status = tk.Label(right, text="●  WAITING FOR IMAGE", bg=PANEL,
                               fg=ACCENT, font=("Consolas", 9, "bold"))
        self.status.pack(anchor="w", pady=(6, 12))
        tk.Label(right, text="DETECTED CLUES", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.output = tk.Text(right, bg="#0d1219", fg=TEXT, insertbackground=TEXT,
                              relief="flat", wrap="word", font=("Consolas", 9),
                              padx=12, pady=12, height=18)
        self.output.pack(fill="both", expand=True, pady=(7, 12))
        self.output.insert("1.0", "Upload a screenshot, choose a scan mode, then press ANALYSE.\n\n"
                                  "GeoHelper extracts visible text and basic image properties. "
                                  "It does not guess an exact location.")
        self.output.configure(state="disabled")

        footer = tk.Frame(self, bg=BG)
        footer.pack(fill="x", padx=28, pady=(0, 18))
        tk.Label(footer, text="POST-ROUND REVIEW TOOL  •  NO LIVE TELEMETRY",
                 bg=BG, fg=MUTED, font=("Consolas", 8)).pack(side="left")
        tk.Label(footer, text="BUILD 0.1.0", bg=BG, fg=MUTED,
                 font=("Consolas", 8)).pack(side="right")

    def upload(self):
        selected = filedialog.askopenfilename(
            title="Choose a GeoGuessr screenshot",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.bmp"),
                       ("All files", "*.*")])
        if not selected:
            return
        self.image_path = Path(selected)
        self._show_preview()
        self.file_label.configure(text=self.image_path.name)
        self.status.configure(text="●  IMAGE LOADED", fg=ACCENT)

    def _show_preview(self):
        try:
            image = Image.open(self.image_path)
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((680, 520))
            self.preview_ref = ImageTk.PhotoImage(image)
            self.preview.configure(image=self.preview_ref, text="")
        except Exception as exc:
            messagebox.showerror("Image error", str(exc))

    def _set_output(self, content: str):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", content)
        self.output.configure(state="disabled")

    def analyse(self):
        if not self.image_path:
            messagebox.showinfo("No image", "Upload a screenshot first.")
            return
        self.status.configure(text="●  ANALYSING…", fg="#f0c674")
        self.update_idletasks()
        try:
            result = scan_image(self.image_path, self.mode.get())
            lines = [
                f"MODE: {self.mode.get().upper()}",
                f"SIZE: {result.image_size[0]} × {result.image_size[1]}",
                f"FORMAT: {result.image_mode}",
                "",
                "IMAGE CHECKS",
                *[f"• {note}" for note in result.notes],
                "",
                "TEXT FOUND BY OCR",
                result.ocr_text if result.ocr_text else "(No readable text extracted.)",
                "",
                "NEXT STEP",
                "Compare multiple clues before deciding on a country or broad region.",
                "OCR can misread signs, and image colour statistics are not location evidence."
            ]
            self._set_output("\n".join(lines))
            self.status.configure(text="●  ANALYSIS COMPLETE", fg=ACCENT)
        except Exception as exc:
            self.status.configure(text="●  ANALYSIS FAILED", fg="#f08a8a")
            messagebox.showerror("Analysis error", str(exc))


if __name__ == "__main__":
    GeoHelper().mainloop()
