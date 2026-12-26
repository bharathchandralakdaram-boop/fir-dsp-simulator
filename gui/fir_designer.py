"""
gui/fir_designer.py
FIR Filter Design panel – coefficients, impulse response, frequency response,
Z-plane visualization.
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
from core.metrics import format_metric
from core.fir_filters import FIRFilterDesigner, FIRFilterSpec, WINDOW_LABELS, FILTER_LABELS
from core.plotting import (make_frequency_response_figure, make_impulse_step_figure,
                            make_pole_zero_figure)


class FIRDesignerPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._designer = FIRFilterDesigner()
        self._result = None
        self._build()

    def _build(self):
        tk.Label(self, text="🔧  FIR Filter Designer",
                 font=FONT_TITLE, fg=C_ACCENT, bg=C_BG).pack(
                     anchor="w", padx=20, pady=(14, 2))
        separator(self, C_ACCENT).pack(fill="x", padx=20, pady=(0, 8))

        main = tk.Frame(self, bg=C_BG)
        main.pack(fill="both", expand=True, padx=10, pady=4)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        self._build_controls(main)
        self._build_tabs(main)

    # ── Controls ───────────────────────────────────────────────────────────────
    def _build_controls(self, parent):
        ctrl = card_frame(parent, width=270)
        ctrl.grid(row=0, column=0, sticky="nsew", padx=(10, 6), pady=4)
        ctrl.pack_propagate(False)

        section_header(ctrl, "Filter Specification").pack(
            anchor="w", padx=12, pady=(12, 4))
        separator(ctrl).pack(fill="x", padx=12, pady=(0, 8))

        lbl_vals = [
            ("Filter Type", None),
            ("Window Function", None),
            ("Sampling Freq (Hz)", "1000"),
            ("Cutoff Freq (Hz)", "100"),
            ("High Cutoff (Hz)\n(bandpass/stop)", "200"),
            ("Filter Order", "64"),
            ("Kaiser Beta", "8.6"),
        ]

        self._entries = {}

        # Filter type combo
        tk.Label(ctrl, text="Filter Type", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._ftype = ttk.Combobox(ctrl, values=FILTER_LABELS,
                                    state="readonly", width=24)
        self._ftype.set("Low Pass")
        self._ftype.pack(padx=12, pady=(2, 8), fill="x")

        # Window combo
        tk.Label(ctrl, text="Window Function", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._window = ttk.Combobox(ctrl, values=WINDOW_LABELS,
                                     state="readonly", width=24)
        self._window.set("Hamming")
        self._window.pack(padx=12, pady=(2, 8), fill="x")

        numeric_params = [
            ("Sampling Freq (Hz)", "1000"),
            ("Cutoff Freq (Hz)", "100"),
            ("High Cutoff (Hz)\n(bandpass/stop)", "200"),
            ("Filter Order", "64"),
            ("Kaiser Beta", "8.6"),
        ]
        for label, default in numeric_params:
            tk.Label(ctrl, text=label, font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
            e = ttk.Entry(ctrl, width=24)
            e.insert(0, default)
            e.pack(padx=12, pady=(2, 6), fill="x")
            self._entries[label] = e

        separator(ctrl).pack(fill="x", padx=12, pady=6)
        ttk.Button(ctrl, text="⚙  Design Filter",
                   bootstyle="primary", width=24,
                   command=self._design).pack(padx=12, pady=4)
        ttk.Button(ctrl, text="💾  Save Filter",
                   bootstyle="success outline", width=24,
                   command=self._save).pack(padx=12, pady=4)

        self._status = tk.Label(ctrl, text="Ready", font=FONT_SMALL,
                                 fg=C_GREEN, bg=C_CARD, wraplength=230)
        self._status.pack(padx=12, pady=8)

        # Metrics display
        separator(ctrl).pack(fill="x", padx=12, pady=4)
        self._metrics_frame = tk.Frame(ctrl, bg=C_CARD)
        self._metrics_frame.pack(fill="x", padx=12, pady=4)

    def _show_metrics(self):
        for w in self._metrics_frame.winfo_children():
            w.destroy()
        r = self._result
        items = [
            ("Order", str(len(r.coefficients) - 1)),
            ("Passband Ripple", format_metric(r.passband_ripple_db, 4, " dB")),
            ("Stopband Atten.", format_metric(r.stopband_atten_db, 2, " dB")),
            ("Transition Width", format_metric(r.transition_width_hz, 2, " Hz")),
            ("Design Time", f"{r.design_time_ms:.3f} ms"),
        ]
        for k, v in items:
            row = tk.Frame(self._metrics_frame, bg=C_CARD)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=k + ":", font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg=C_CARD).pack(side="left")
            tk.Label(row, text=v, font=FONT_MONO,
                     fg=C_ACCENT, bg=C_CARD).pack(side="right")

    # ── Tab area ───────────────────────────────────────────────────────────────
    def _build_tabs(self, parent):
        tab_frame = tk.Frame(parent, bg=C_BG)
        tab_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=4)
        tab_frame.rowconfigure(1, weight=1)
        tab_frame.columnconfigure(0, weight=1)

        nb = ttk.Notebook(tab_frame, bootstyle="dark")
        nb.pack(fill="both", expand=True)

        self._tab_freq   = tk.Frame(nb, bg=C_BG)
        self._tab_imp    = tk.Frame(nb, bg=C_BG)
        self._tab_coeff  = tk.Frame(nb, bg=C_BG)
        self._tab_pz     = tk.Frame(nb, bg=C_BG)

        nb.add(self._tab_freq,  text=" Frequency Response ")
        nb.add(self._tab_imp,   text=" Impulse / Step ")
        nb.add(self._tab_coeff, text=" Coefficients ")
        nb.add(self._tab_pz,    text=" Z-Plane ")

        for tab in (self._tab_freq, self._tab_imp, self._tab_pz):
            tk.Label(tab, text="Design a filter to view plots",
                     font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack(expand=True)

        # Coefficient table placeholder
        self._coeff_tree_frame = tk.Frame(self._tab_coeff, bg=C_BG)
        self._coeff_tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        tk.Label(self._coeff_tree_frame,
                 text="Design a filter to see coefficients",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack(expand=True)

    # ── Design action ──────────────────────────────────────────────────────────
    def _design(self):
        try:
            ftype_map = {
                "Low Pass": "lowpass", "High Pass": "highpass",
                "Band Pass": "bandpass", "Band Stop": "bandstop"
            }
            win_map = {
                "Hanning": "hann", "Hamming": "hamming",
                "Blackman": "blackman", "Kaiser": "kaiser"
            }

            spec = FIRFilterSpec(
                filter_type=ftype_map[self._ftype.get()],
                window=win_map[self._window.get()],
                fs=float(self._entries["Sampling Freq (Hz)"].get()),
                cutoff=float(self._entries["Cutoff Freq (Hz)"].get()),
                cutoff_high=float(self._entries["High Cutoff (Hz)\n(bandpass/stop)"].get()),
                order=int(self._entries["Filter Order"].get()),
                kaiser_beta=float(self._entries["Kaiser Beta"].get()),
            )

            self._result = self._designer.design(spec)
            self._status.configure(
                text=f"✔ Filter designed  |  {len(self._result.coefficients)} taps",
                fg=C_GREEN)

            self._show_metrics()
            self._plot_freq_response()
            self._plot_impulse_step()
            self._plot_coefficients()
            self._plot_pz()

        except Exception as ex:
            messagebox.showerror("Design Error", str(ex))
            self._status.configure(text=f"✗ {ex}", fg=C_RED)

    def _clear_tab(self, tab):
        for w in tab.winfo_children():
            w.destroy()

    def _embed_fig(self, tab, fig):
        self._clear_tab(tab)
        canvas = FigureCanvasTkAgg(fig, master=tab)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar = NavigationToolbar2Tk(canvas, tab)
        toolbar.update()
        toolbar.configure(background=C_BG)
        plt.close(fig)

    def _plot_freq_response(self):
        r = self._result
        fig = make_frequency_response_figure(
            r.w, r.magnitude_db, r.phase_deg, r.group_delay,
            title=f"{self._ftype.get()} – {self._window.get()}"
        )
        self._embed_fig(self._tab_freq, fig)

    def _plot_impulse_step(self):
        fig = make_impulse_step_figure(
            self._result.impulse_response,
            self._result.step_response)
        self._embed_fig(self._tab_imp, fig)

    def _plot_coefficients(self):
        for w in self._coeff_tree_frame.winfo_children():
            w.destroy()

        coeffs = self._result.coefficients

        # Treeview table
        cols = ("Index", "Coefficient")
        tree = ttk.Treeview(self._coeff_tree_frame, columns=cols,
                            show="headings", height=20, bootstyle="dark")
        vsb = ttk.Scrollbar(self._coeff_tree_frame,
                            orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=180, anchor="center")
        for i, c in enumerate(coeffs):
            tree.insert("", "end", values=(i, f"{c:.10f}"))
        tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

    def _plot_pz(self):
        if self._result.zeros is not None:
            fig = make_pole_zero_figure(self._result.zeros)
            self._embed_fig(self._tab_pz, fig)

    def _save(self):
        if self._result is None:
            messagebox.showwarning("No Filter", "Design a filter first.")
            return
        self.state["filter_result"] = self._result
        self.state["filtered"] = None
        self._status.configure(text="✔ Filter saved to state", fg=C_GREEN)
