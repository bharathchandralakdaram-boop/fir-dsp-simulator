"""
gui/home.py
Home page – project info, team, animated DSP banner.
KL University Hyderabad – ECE Mini Project
"""

import tkinter as tk
import math, time, threading
from gui.style import *


class HomePage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C_BG)
        self._build()

    def _build(self):
        # ── Scrollable canvas ──────────────────────────────────────────────────
        canvas = tk.Canvas(self, bg=C_BG, highlightthickness=0)
        vsb = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=C_BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _on_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win_id, width=canvas.winfo_width())

        inner.bind("<Configure>", _on_configure)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(
            win_id, width=e.width))

        self._build_header(inner)
        self._build_banner(inner)
        self._build_info_cards(inner)
        self._build_team(inner)
        self._build_architecture(inner)

    # ── Header banner ──────────────────────────────────────────────────────────
    def _build_header(self, parent):
        frm = tk.Frame(parent, bg="#010409", pady=20)
        frm.pack(fill="x", padx=0)

        tk.Label(frm, text="🎓  KL University Hyderabad",
                 font=("Segoe UI", 11), fg=C_TEXT_DIM, bg="#010409").pack()
        tk.Label(frm,
                 text="Design & Analysis of Linear Phase FIR Filters",
                 font=("Segoe UI", 20, "bold"), fg=C_ACCENT, bg="#010409",
                 wraplength=760, justify="center").pack(pady=(4, 0))
        tk.Label(frm,
                 text="for Signal Processing Applications",
                 font=("Segoe UI", 14), fg=C_TEXT, bg="#010409").pack()
        tk.Label(frm,
                 text="B.Tech ECE Mini Project  ·  Review-4 Final Demonstration",
                 font=FONT_SMALL, fg=C_TEXT_DIM, bg="#010409").pack(pady=(6, 0))

    # ── Animated DSP Waveform banner ───────────────────────────────────────────
    def _build_banner(self, parent):
        frm = tk.Frame(parent, bg=C_BG)
        frm.pack(fill="x", padx=20, pady=(10, 0))

        self._ban_canvas = tk.Canvas(frm, height=80, bg="#010409",
                                     highlightthickness=0)
        self._ban_canvas.pack(fill="x")
        self._ban_t = 0.0
        self._animate_banner()

    def _animate_banner(self):
        c = self._ban_canvas
        c.delete("all")
        w = max(c.winfo_width(), 400)
        h = 80
        cx, cy = w / 2, h / 2
        pts1, pts2 = [], []
        for i in range(w):
            x = i
            y1 = cy + 22 * math.sin(2 * math.pi * (i / w * 3 + self._ban_t))
            y2 = cy + 14 * math.sin(2 * math.pi * (i / w * 6 + self._ban_t * 1.5))
            pts1 += [x, y1]
            pts2 += [x, y2]
        if len(pts1) >= 4:
            c.create_line(pts1, fill=C_ACCENT, width=2, smooth=True)
        if len(pts2) >= 4:
            c.create_line(pts2, fill=C_GREEN, width=1, smooth=True)

        c.create_text(cx, cy, text="◈  DSP Laboratory Simulator  ◈",
                      fill=C_TEXT, font=("Segoe UI", 11, "bold"))

        self._ban_t += 0.012
        c.after(40, self._animate_banner)

    # ── Info cards (objective / dept / guides) ─────────────────────────────────
    def _build_info_cards(self, parent):
        row = tk.Frame(parent, bg=C_BG)
        row.pack(fill="x", padx=20, pady=14)

        cards = [
            ("🎯 Objective",
             "Design, simulate, analyze, and compare Linear Phase FIR Filters\n"
             "using Hanning, Hamming, Blackman, and Kaiser windows.\n"
             "Evaluate SNR, MSE, passband ripple, stopband attenuation,\n"
             "and transition width for each configuration.",
             C_ACCENT),
            ("🏛️ Department",
             "Electronics & Communication Engineering (ECE)\nSection: 2\n"
             "KL University Hyderabad\nAziznagar Campus",
             C_GREEN),
            ("👨‍🏫 Project Guides",
             "Dr. Jitendra Sharma\nDr. Vivek Pathak\n\n"
             "Academic Year 2024–25",
             C_PURPLE),
        ]

        for title, body, color in cards:
            c = tk.Frame(row, bg=C_CARD,
                         highlightbackground=color, highlightthickness=1)
            c.pack(side="left", expand=True, fill="both", padx=6, pady=4)
            tk.Label(c, text=title, font=FONT_SUB,
                     fg=color, bg=C_CARD).pack(anchor="w", padx=12, pady=(10, 4))
            separator(c, color).pack(fill="x", padx=12)
            tk.Label(c, text=body, font=FONT_BODY, fg=C_TEXT,
                     bg=C_CARD, justify="left",
                     wraplength=220).pack(anchor="w", padx=12, pady=(6, 12))

    # ── Team Members ───────────────────────────────────────────────────────────
    def _build_team(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=6)

        section_header(frm, "👨‍💻  Team Members").pack(anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_ACCENT).pack(fill="x", padx=16, pady=(0, 8))

        members = [
            ("2510040033", "S. Shreyansh Rao"),
            ("2510040077", "T. Ashrith Reddy"),
            ("2510040010", "G. Hari Chandra Reddy"),
            ("2510040031", "L. Bharath Chandra"),
        ]
        row = tk.Frame(frm, bg=C_CARD)
        row.pack(fill="x", padx=16, pady=(0, 12))

        for reg, name in members:
            card = tk.Frame(row, bg="#010409",
                            highlightbackground=C_BORDER,
                            highlightthickness=1)
            card.pack(side="left", expand=True, fill="both", padx=6, pady=4)
            tk.Label(card, text=reg, font=FONT_MONO,
                     fg=C_ORANGE, bg="#010409").pack(pady=(8, 2))
            tk.Label(card, text=name, font=("Segoe UI", 9, "bold"),
                     fg=C_TEXT, bg="#010409",
                     wraplength=150, justify="center").pack(pady=(0, 8), padx=8)

    # ── Architecture Diagram ───────────────────────────────────────────────────
    def _build_architecture(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=6)

        section_header(frm, "🗺️  System Architecture").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_PURPLE).pack(fill="x", padx=16, pady=(0, 8))

        c = tk.Canvas(frm, bg=C_CARD, height=240, highlightthickness=0)
        c.pack(fill="x", padx=16, pady=(0, 12))
        c.update_idletasks()
        self._draw_arch(c)
        c.bind("<Configure>", lambda e, cv=c: self._draw_arch(cv))

    def _draw_arch(self, c):
        c.delete("all")
        W = max(c.winfo_width(), 400)
        H = 240
        nodes = [
            "Signal\nGenerator", "Noise\nAddition", "FIR Filter\nDesigner",
            "Frequency\nAnalysis", "Window\nComparison", "Performance\nDashboard"
        ]
        colors = [C_ACCENT, C_ORANGE, C_GREEN, C_PURPLE, C_RED, C_TEXT_DIM]
        n = len(nodes)
        xs = [W * (i + 1) / (n + 1) for i in range(n)]
        y = H / 2
        r = 36

        for i in range(len(xs) - 1):
            c.create_line(xs[i] + r, y, xs[i + 1] - r, y,
                          fill=C_BORDER, width=2, arrow="last",
                          arrowshape=(8, 10, 4))

        for i, (label, clr, x) in enumerate(zip(nodes, colors, xs)):
            c.create_oval(x - r, y - r, x + r, y + r,
                          fill=C_CARD, outline=clr, width=2)
            c.create_text(x, y, text=label, fill=clr,
                          font=("Segoe UI", 8, "bold"), justify="center")

        c.create_text(W / 2, H - 14,
                      text="FIR Filter DSP Simulator  –  KL University Hyderabad  –  ECE",
                      fill=C_TEXT_DIM, font=FONT_SMALL)
