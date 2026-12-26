"""
gui/signal_generator.py
Interactive signal + noise generation panel.
KL University Hyderabad – ECE Mini Project
"""

import tkinter as tk
from tkinter import messagebox
import numpy as np
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.pyplot as plt

from gui.style import *
from core.signal_utils import SignalGenerator, NoiseGenerator


class SignalGeneratorPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._gen = SignalGenerator()
        self._noise_gen = NoiseGenerator()
        self._t = None
        self._original = None
        self._noisy = None
        self._build()

    def _build(self):
        # ── Title ──────────────────────────────────────────────────────────────
        tk.Label(self, text="📡  Signal Generator",
                 font=FONT_TITLE, fg=C_ACCENT, bg=C_BG).pack(
                     anchor="w", padx=20, pady=(14, 2))
        separator(self, C_ACCENT).pack(fill="x", padx=20, pady=(0, 8))

        # ── Two-column layout ─────────────────────────────────────────────────
        main = tk.Frame(self, bg=C_BG)
        main.pack(fill="both", expand=True, padx=10, pady=4)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        self._build_controls(main)
        self._build_plot_area(main)

    # ── Left panel (controls) ──────────────────────────────────────────────────
    def _build_controls(self, parent):
        ctrl = card_frame(parent, width=260)
        ctrl.grid(row=0, column=0, sticky="nsew", padx=(10, 6), pady=4)
        ctrl.pack_propagate(False)

        section_header(ctrl, "Signal Parameters").pack(
            anchor="w", padx=12, pady=(12, 4))
        separator(ctrl).pack(fill="x", padx=12, pady=(0, 8))

        # Signal type
        tk.Label(ctrl, text="Signal Type", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._sig_type = ttk.Combobox(ctrl,
                                       values=["Sine", "Cosine", "Square",
                                               "Triangle", "Composite"],
                                       state="readonly", width=22)
        self._sig_type.set("Sine")
        self._sig_type.pack(padx=12, pady=(2, 8), fill="x")

        params = [
            ("Amplitude", "1.0"),
            ("Frequency (Hz)", "50"),
            ("Sampling Freq (Hz)", "1000"),
            ("Duration (s)", "1.0"),
        ]
        self._entries = {}
        for label, default in params:
            tk.Label(ctrl, text=label, font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
            e = ttk.Entry(ctrl, width=22)
            e.insert(0, default)
            e.pack(padx=12, pady=(2, 8), fill="x")
            self._entries[label] = e

        separator(ctrl).pack(fill="x", padx=12, pady=4)
        section_header(ctrl, "Noise Parameters").pack(
            anchor="w", padx=12, pady=(4, 4))

        tk.Label(ctrl, text="Noise Type", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._noise_type = ttk.Combobox(ctrl,
                                         values=["Gaussian", "White", "Random",
                                                 "None"],
                                         state="readonly", width=22)
        self._noise_type.set("Gaussian")
        self._noise_type.pack(padx=12, pady=(2, 8), fill="x")

        tk.Label(ctrl, text="SNR / Amplitude", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._noise_param = ttk.Entry(ctrl, width=22)
        self._noise_param.insert(0, "20")
        self._noise_param.pack(padx=12, pady=(2, 8), fill="x")

        separator(ctrl).pack(fill="x", padx=12, pady=6)

        ttk.Button(ctrl, text="▶  Generate Signal",
                   bootstyle="primary", width=22,
                   command=self._generate).pack(padx=12, pady=4)
        ttk.Button(ctrl, text="🔄  Clear",
                   bootstyle="secondary outline", width=22,
                   command=self._clear).pack(padx=12, pady=4)
        ttk.Button(ctrl, text="💾  Save to State",
                   bootstyle="success outline", width=22,
                   command=self._save_state).pack(padx=12, pady=4)

        # Status
        self._status = tk.Label(ctrl, text="Ready", font=FONT_SMALL,
                                 fg=C_GREEN, bg=C_CARD, wraplength=220)
        self._status.pack(padx=12, pady=8)

    # ── Right panel (plots) ────────────────────────────────────────────────────
    def _build_plot_area(self, parent):
        self._plot_frame = tk.Frame(parent, bg=C_BG)
        self._plot_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=4)

        tk.Label(self._plot_frame,
                 text="Waveform Preview – generate a signal to begin",
                 font=FONT_BODY, fg=C_TEXT_DIM,
                 bg=C_BG).pack(expand=True)

    # ── Actions ────────────────────────────────────────────────────────────────
    def _get_float(self, key, default=0.0):
        try:
            return float(self._entries[key].get())
        except ValueError:
            raise ValueError(f"{key} must be a number.")

    def _generate(self):
        try:
            amp  = self._get_float("Amplitude", 1.0)
            freq = self._get_float("Frequency (Hz)", 50.0)
            fs   = self._get_float("Sampling Freq (Hz)", 1000.0)
            dur  = self._get_float("Duration (s)", 0.1)
            sig_type = self._sig_type.get().lower()

            gen = SignalGenerator(fs, dur)
            t = gen.get_time_axis()

            if sig_type == "sine":
                sig = gen.sine_wave(amp, freq)
            elif sig_type == "cosine":
                sig = gen.cosine_wave(amp, freq)
            elif sig_type == "square":
                sig = gen.square_wave(amp, freq)
            elif sig_type == "triangle":
                sig = gen.triangle_wave(amp, freq)
            else:  # composite
                components = [
                    {"type": "sine",   "amplitude": amp,       "frequency": freq},
                    {"type": "cosine", "amplitude": amp * 0.5, "frequency": freq * 2},
                    {"type": "sine",   "amplitude": amp * 0.3, "frequency": freq * 3},
                ]
                sig = gen.composite_signal(components)


            # Noise
            noise_type = self._noise_type.get().lower()
            noise_param = float(self._noise_param.get())
            if noise_type == "gaussian":
                noise = self._noise_gen.gaussian_noise(sig, snr_db=noise_param)
            elif noise_type == "white":
                noise = self._noise_gen.white_noise(len(sig), amplitude=noise_param)
            elif noise_type == "random":
                noise = self._noise_gen.random_noise(len(sig), amplitude=noise_param)
            else:
                noise = np.zeros(len(sig))

            self._noisy = self._noise_gen.add_noise(sig, noise)
            self._t, self._original, self._gen = t, sig, gen

            self._plot()
            self._status.configure(text=f"✔ Signal generated  |  N={len(t)} samples",
                                   fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Generation Error", str(ex))
            self._status.configure(text=f"✗ Error: {ex}", fg=C_RED)

    def _plot(self):
        for w in self._plot_frame.winfo_children():
            w.destroy()

        fig, axes = plt.subplots(3, 1, figsize=(9, 6.5), dpi=95)
        fig.patch.set_facecolor(C_BG)

        data = [
            (self._t, self._original, "Original Signal", C_ACCENT),
            (self._t, self._noisy, "Noisy Signal", C_ORANGE),
            (self._t, self._noisy - self._original, "Noise Component", C_RED),
        ]

        for ax, (t, s, title, clr) in zip(axes, data):
            ax.set_facecolor("#161b22")
            ax.plot(t, s, color=clr, linewidth=1.0)
            ax.set_title(title, color=C_TEXT, fontsize=9, fontweight='bold')
            ax.set_xlabel("Time (s)", color=C_TEXT_DIM, fontsize=8)
            ax.set_ylabel("Amplitude", color=C_TEXT_DIM, fontsize=8)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=7)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            ax.grid(True, color=C_BORDER, linewidth=0.4, alpha=0.7)

        fig.tight_layout(pad=1.2)

        canvas = FigureCanvasTkAgg(fig, master=self._plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        toolbar = NavigationToolbar2Tk(canvas, self._plot_frame)
        toolbar.update()
        toolbar.configure(background=C_BG)

        plt.close(fig)

    def _clear(self):
        for w in self._plot_frame.winfo_children():
            w.destroy()
        tk.Label(self._plot_frame,
                 text="Cleared – generate a new signal",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack(expand=True)
        self._t = None
        self._original = None
        self._noisy = None
        self._status.configure(text="Cleared", fg=C_TEXT_DIM)

    def _save_state(self):
        if self._t is None:
            messagebox.showwarning("No Signal", "Generate a signal first.")
            return
        self.state["t"] = self._t
        self.state["fs"] = self._gen.fs
        self.state["filtered"] = None
        self.state["original"] = self._original
        self.state["noisy"] = self._noisy
        self._status.configure(text="✔ Saved to global state", fg=C_GREEN)
