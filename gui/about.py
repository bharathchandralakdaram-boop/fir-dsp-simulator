"""
gui/about.py
About page – project info, tech stack, acknowledgements, animated canvas.
KL University Hyderabad – ECE Mini Project
"""

import tkinter as tk
import math
from gui.style import *


class AboutPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=C_BG)
        self._build()

    def _build(self):
        canvas = tk.Canvas(self, bg=C_BG, highlightthickness=0)
        vsb = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        inner = tk.Frame(canvas, bg=C_BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _resize(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win_id, width=canvas.winfo_width())

        inner.bind("<Configure>", _resize)
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfig(win_id, width=e.width))

        self._build_hero(inner)
        self._build_project_desc(inner)
        self._build_tech_stack(inner)
        self._build_team_cards(inner)
        self._build_dsp_concepts(inner)
        self._build_footer(inner)

    # ── Hero banner ────────────────────────────────────────────────────────────
    def _build_hero(self, parent):
        frm = tk.Frame(parent, bg="#010409", pady=20)
        frm.pack(fill="x")

        # Animated DSP visualisation
        self._hero_c = tk.Canvas(frm, height=100, bg="#010409",
                                  highlightthickness=0)
        self._hero_c.pack(fill="x", padx=20, pady=(0, 10))
        self._hero_t = 0.0
        self._animate_hero()

        tk.Label(frm,
                 text="ℹ️  About This Project",
                 font=FONT_TITLE, fg=C_ACCENT, bg="#010409").pack(pady=(0, 4))
        tk.Label(frm,
                 text="Design and Analysis of Linear Phase FIR Filters\n"
                      "for Signal Processing Applications",
                 font=("Segoe UI", 13, "bold"), fg=C_TEXT,
                 bg="#010409", justify="center").pack()
        tk.Label(frm,
                 text="B.Tech ECE Mini Project  ·  KL University Hyderabad  ·  Section 2",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg="#010409").pack(pady=(4, 0))

    def _animate_hero(self):
        c = self._hero_c
        c.delete("all")
        w = max(c.winfo_width(), 400)
        h = 100

        # Multiple animated sine waves forming a DSP-style display
        for offset, color, amplitude, freq in [
            (0.0, C_ACCENT,  30, 2.5),
            (0.5, C_GREEN,   18, 4.0),
            (1.0, C_ORANGE,  10, 6.0),
        ]:
            pts = []
            for i in range(w):
                x = i
                y = h / 2 + amplitude * math.sin(
                    2 * math.pi * (i / w * freq + self._hero_t + offset))
                pts += [x, y]
            if len(pts) >= 4:
                c.create_line(pts, fill=color, width=2, smooth=True)

        # Frequency domain bar chart (right half)
        bar_count = 20
        bx_start = int(w * 0.7)
        bw = (w - bx_start - 10) // bar_count
        for i in range(bar_count):
            bh = (15 + 35 * abs(math.sin(i * 0.7 + self._hero_t * 3)))
            x0 = bx_start + i * bw
            clr = C_ACCENT if i < bar_count // 2 else C_PURPLE
            c.create_rectangle(x0, h - bh - 4, x0 + bw - 1, h - 4,
                                fill=clr, outline="")

        # Labels
        c.create_text(w * 0.18, h / 2,
                      text="Time Domain", fill=C_TEXT_DIM,
                      font=("Segoe UI", 8))
        c.create_text(bx_start + (w - bx_start) / 2, 10,
                      text="Freq Domain", fill=C_TEXT_DIM,
                      font=("Segoe UI", 8))
        # Divider
        c.create_line(int(w * 0.65), 0, int(w * 0.65), h,
                      fill=C_BORDER, dash=(4, 4))

        self._hero_t += 0.015
        c.after(40, self._animate_hero)

    # ── Project Description ────────────────────────────────────────────────────
    def _build_project_desc(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "🎯  Project Objective").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_ACCENT).pack(fill="x", padx=16, pady=(0, 8))

        desc = (
            "This project develops a professional DSP Laboratory Simulator for the design, "
            "simulation, and analysis of Linear Phase Finite Impulse Response (FIR) Filters. "
            "The software implements four window-based filter design techniques—Hanning, Hamming, "
            "Blackman, and Kaiser—applied to Low Pass, High Pass, Band Pass, and Band Stop "
            "configurations.\n\n"
            "The application provides:\n"
            "  • Real-time signal generation with controllable noise addition\n"
            "  • Interactive FIR filter design using scipy.signal.firwin()\n"
            "  • Animated convolution visualization (FIR tap simulation)\n"
            "  • Comprehensive frequency analysis (FFT, PSD, Spectrogram, Group Delay)\n"
            "  • Side-by-side window function comparison with ranking\n"
            "  • Performance metrics: SNR, MSE, RMSE, Delay-aligned Error Power Reduction %, Passband Ripple, "
            "Stopband Attenuation\n"
            "  • Professional PDF / CSV / PNG export capabilities\n\n"
            "The software resembles a MATLAB DSP Toolbox and serves as an educational "
            "platform for DSP coursework at KL University Hyderabad."
        )
        tk.Label(frm, text=desc, font=FONT_BODY, fg=C_TEXT,
                 bg=C_CARD, justify="left", wraplength=760).pack(
                     anchor="w", padx=16, pady=(0, 12))

    # ── Technology Stack ───────────────────────────────────────────────────────
    def _build_tech_stack(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "🛠️  Technology Stack").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_GREEN).pack(fill="x", padx=16, pady=(0, 8))

        tech = [
            ("Python 3.12+",      "Core programming language",                  C_ACCENT),
            ("NumPy",             "Numerical computing & array operations",      C_GREEN),
            ("SciPy",             "Signal processing: firwin, freqz, lfilter",  C_GREEN),
            ("Matplotlib",        "2D plotting, animations, embedded figures",   C_ORANGE),
            ("ttkbootstrap",      "Modern dark-themed GUI framework",            C_PURPLE),
            ("Tkinter",           "Native Python GUI toolkit",                   C_ACCENT),
            ("ReportLab",         "Professional PDF report generation",          C_ORANGE),
            ("Pillow",            "Image processing and figure embedding",       C_PURPLE),
        ]

        row = tk.Frame(frm, bg=C_CARD)
        row.pack(fill="x", padx=16, pady=(0, 12))

        for i, (name, desc, color) in enumerate(tech):
            col = i % 2
            if i % 2 == 0:
                rw = tk.Frame(row, bg=C_CARD)
                rw.pack(fill="x", pady=2)

            cell = tk.Frame(rw, bg="#010409",
                            highlightbackground=color, highlightthickness=1)
            cell.pack(side="left", expand=True, fill="both", padx=4, pady=2)
            tk.Label(cell, text=name, font=FONT_SUB,
                     fg=color, bg="#010409").pack(anchor="w", padx=10, pady=(6, 0))
            tk.Label(cell, text=desc, font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg="#010409",
                     wraplength=320).pack(anchor="w", padx=10, pady=(0, 6))

    # ── Team Cards ─────────────────────────────────────────────────────────────
    def _build_team_cards(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "👨‍💻  Development Team").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_PURPLE).pack(fill="x", padx=16, pady=(0, 8))

        members = [
            ("2510040033", "S. Shreyansh Rao",
             "Signal Generation\n& Core DSP",     C_ACCENT),
            ("2510040077", "T. Ashrith Reddy",
             "Filter Design\n& Frequency Analysis", C_GREEN),
            ("2510040010", "G. Hari Chandra Reddy",
             "GUI Development\n& Visualisation",   C_ORANGE),
            ("2510040031", "L. Bharath Chandra",
             "Metrics, Report\n& Animation",       C_PURPLE),
        ]

        row = tk.Frame(frm, bg=C_CARD)
        row.pack(fill="x", padx=16, pady=(0, 12))

        for reg, name, role, color in members:
            card = tk.Frame(row, bg="#010409",
                            highlightbackground=color, highlightthickness=2)
            card.pack(side="left", expand=True, fill="both", padx=8, pady=4)

            # Avatar circle (canvas)
            av = tk.Canvas(card, width=54, height=54, bg="#010409",
                           highlightthickness=0)
            av.pack(pady=(10, 4))
            av.create_oval(4, 4, 50, 50, fill=color, outline="")
            initials = "".join([w[0] for w in name.split()[:2]])
            av.create_text(27, 27, text=initials, fill="white",
                           font=("Segoe UI", 13, "bold"))

            tk.Label(card, text=name, font=("Segoe UI", 9, "bold"),
                     fg=C_TEXT, bg="#010409",
                     wraplength=140, justify="center").pack(padx=8)
            tk.Label(card, text=reg, font=FONT_MONO,
                     fg=color, bg="#010409").pack()
            tk.Label(card, text=role, font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg="#010409",
                     justify="center").pack(pady=(2, 10), padx=8)

    # ── DSP Concepts ───────────────────────────────────────────────────────────
    def _build_dsp_concepts(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "📚  Key DSP Concepts Covered").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_ORANGE).pack(fill="x", padx=16, pady=(0, 8))

        concepts = [
            ("Linear Phase FIR Filters",
             "Symmetric coefficients guarantee linear phase, meaning all frequencies "
             "experience equal group delay — essential for phase-critical applications."),
            ("Window Design Method",
             "The window method truncates the ideal infinite impulse response using "
             "a finite window. Different windows offer trade-offs between main lobe "
             "width and sidelobe attenuation."),
            ("Hanning Window",
             "Provides better sidelobe suppression (~44 dB) than rectangular window. "
             "Smooth roll-off at edges reduces spectral leakage."),
            ("Hamming Window",
             "Optimised for -42 dB peak sidelobe level. Slightly wider main lobe "
             "than Hanning but better sidelobe control."),
            ("Blackman Window",
             "Achieves ~74 dB stopband attenuation at the cost of a wider transition "
             "band. Preferred for high-rejection applications."),
            ("Kaiser Window",
             "Parameterised by β — higher β increases stopband attenuation but widens "
             "transition band. Provides the best design flexibility."),
            ("Convolution",
             "FIR filtering is implemented as discrete convolution: y[n] = Σ h[k]·x[n-k]. "
             "Linear phase requires the impulse response to be symmetric."),
            ("Frequency Response",
             "Computed via DTFT (freqz). The magnitude response characterises "
             "passband, stopband, and transition band. Group delay should be constant "
             "for linear-phase filters."),
        ]

        for i in range(0, len(concepts), 2):
            rw = tk.Frame(frm, bg=C_CARD)
            rw.pack(fill="x", padx=16, pady=2)
            for j in range(2):
                if i + j < len(concepts):
                    title, body = concepts[i + j]
                    cell = tk.Frame(rw, bg="#010409",
                                    highlightbackground=C_BORDER,
                                    highlightthickness=1)
                    cell.pack(side="left", expand=True, fill="both",
                              padx=4, pady=2)
                    tk.Label(cell, text=title, font=FONT_SUB,
                             fg=C_ACCENT, bg="#010409").pack(
                                 anchor="w", padx=10, pady=(8, 2))
                    tk.Label(cell, text=body, font=FONT_SMALL,
                             fg=C_TEXT, bg="#010409", justify="left",
                             wraplength=350).pack(
                                 anchor="w", padx=10, pady=(0, 8))

        separator(frm).pack(fill="x", padx=16, pady=(8, 4))
        tk.Label(frm,
                 text="Guided by:  Dr. Jitendra Sharma  ·  Dr. Vivek Pathak",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg=C_CARD).pack(pady=(0, 12))

    # ── Footer ─────────────────────────────────────────────────────────────────
    def _build_footer(self, parent):
        frm = tk.Frame(parent, bg="#010409", pady=16)
        frm.pack(fill="x")

        tk.Label(frm,
                 text="KL University Hyderabad  ·  Aziznagar Campus  ·  "
                      "Department of ECE  ·  Section 2",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg="#010409").pack()
        tk.Label(frm,
                 text="FIR Filter DSP Simulator  ·  Review-4 Final Demonstration  ·  2024–25",
                 font=FONT_SMALL, fg=C_BORDER, bg="#010409").pack(pady=(4, 0))
