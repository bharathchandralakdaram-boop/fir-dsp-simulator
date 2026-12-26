"""
gui/filter_simulator.py
Animated FIR filtering simulation: apply filter, visualize before/after,
and run the tap-convolution animation.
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
from core.fir_filters import FIRFilterDesigner
from core.plotting import make_overlay_comparison_figure
from core.metrics import evaluate_filter, ensure_sampling_rate, format_metric


class FilterSimulatorPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._designer = FIRFilterDesigner()
        self._filtered = None
        self._anim_obj = None
        self._anim_paused = False
        self._build()

    def _build(self):
        tk.Label(self, text="⚡  Filtering Simulation",
                 font=FONT_TITLE, fg=C_ACCENT, bg=C_BG).pack(
                     anchor="w", padx=20, pady=(14, 2))
        separator(self, C_ACCENT).pack(fill="x", padx=20, pady=(0, 8))

        main = tk.Frame(self, bg=C_BG)
        main.pack(fill="both", expand=True, padx=10, pady=4)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        self._build_controls(main)
        self._build_display(main)

    def _build_controls(self, parent):
        ctrl = card_frame(parent, width=260)
        ctrl.grid(row=0, column=0, sticky="nsew", padx=(10, 6), pady=4)
        ctrl.pack_propagate(False)

        section_header(ctrl, "Simulation Controls").pack(
            anchor="w", padx=12, pady=(12, 4))
        separator(ctrl).pack(fill="x", padx=12, pady=(0, 8))

        tk.Label(ctrl, text="Uses signal & filter from global state.\nGenerate a signal and design\na filter first.",
                 font=FONT_SMALL, fg=C_TEXT_DIM, bg=C_CARD,
                 justify="left", wraplength=220).pack(padx=12, pady=4, anchor="w")

        separator(ctrl).pack(fill="x", padx=12, pady=6)

        ttk.Button(ctrl, text="▶  Run Filtering",
                   bootstyle="primary", width=22,
                   command=self._run_filter).pack(padx=12, pady=4)
        ttk.Button(ctrl, text="🎬  Tap Animation",
                   bootstyle="info outline", width=22,
                   command=self._open_animation).pack(padx=12, pady=4)
        ttk.Button(ctrl, text="🌊  Flow Animation",
                   bootstyle="info outline", width=22,
                   command=self._open_flow_animation).pack(padx=12, pady=4)

        separator(ctrl).pack(fill="x", padx=12, pady=6)

        # Animation speed
        tk.Label(ctrl, text="Animation Speed", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._speed_var = tk.DoubleVar(value=1.0)
        ttk.Scale(ctrl, from_=0.2, to=3.0, variable=self._speed_var,
                  orient="horizontal", bootstyle="primary").pack(
                      fill="x", padx=12, pady=4)

        separator(ctrl).pack(fill="x", padx=12, pady=6)

        # Metrics box
        section_header(ctrl, "Performance Metrics").pack(
            anchor="w", padx=12, pady=(4, 4))
        self._metrics_frame = tk.Frame(ctrl, bg=C_CARD)
        self._metrics_frame.pack(fill="x", padx=12, pady=4)

        self._status = tk.Label(ctrl, text="Ready", font=FONT_SMALL,
                                 fg=C_GREEN, bg=C_CARD, wraplength=230)
        self._status.pack(padx=12, pady=8)

    def _build_display(self, parent):
        self._display = tk.Frame(parent, bg=C_BG)
        self._display.grid(row=0, column=1, sticky="nsew",
                           padx=(0, 10), pady=4)
        tk.Label(self._display,
                 text="Run filtering to view comparison plots",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack(expand=True)

    def _run_filter(self):
        try:
            if self.state.get("original") is None:
                messagebox.showwarning("No Signal", "Generate a signal first.")
                return
            if self.state.get("filter_result") is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return

            fr = self.state["filter_result"]
            ensure_sampling_rate(fr, self.state["fs"])
            original = self.state["original"]
            noisy = self.state.get("noisy", original)
            t = self.state["t"]

            filtered = self._designer.apply_filter(fr.coefficients, noisy)
            self._filtered = filtered
            self.state["filtered"] = filtered

            metrics = evaluate_filter(original, noisy, filtered, fr)
            self._show_metrics(metrics)

            fig = make_overlay_comparison_figure(t, original, noisy, filtered)
            self._embed_fig(fig)

            self._status.configure(
                text=f"✔ Filtering complete | aligned samples: {metrics.compared_samples}" if metrics.compared_samples
                else "Filtering complete. Signal too short for aligned metrics.",
                fg=C_GREEN)

        except Exception as ex:
            messagebox.showerror("Error", str(ex))
            self._status.configure(text=f"✗ {ex}", fg=C_RED)

    def _show_metrics(self, m):
        for w in self._metrics_frame.winfo_children():
            w.destroy()
        items = [
            ("SNR Before", format_metric(m.snr_before, 2, " dB"), C_ORANGE),
            ("SNR After",  format_metric(m.snr_after, 2, " dB"),  C_GREEN),
            ("MSE",        format_metric(m.mse, 5),             C_ACCENT),
            ("RMSE",       format_metric(m.rmse, 5),            C_ACCENT),
            ("Error Red.", format_metric(m.noise_reduction_pct, 1, "%"), C_GREEN),
        ]
        for k, v, clr in items:
            row = tk.Frame(self._metrics_frame, bg=C_CARD)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=k + ":", font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg=C_CARD).pack(side="left")
            tk.Label(row, text=v, font=FONT_MONO,
                     fg=clr, bg=C_CARD).pack(side="right")

    def _embed_fig(self, fig):
        for w in self._display.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(fig, master=self._display)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar = NavigationToolbar2Tk(canvas, self._display)
        toolbar.update()
        toolbar.configure(background=C_BG)
        plt.close(fig)

    def _open_animation(self):
        """Launch FIR tap animation in a new window."""
        if self.state.get("filter_result") is None:
            messagebox.showwarning("No Filter", "Design a filter first.")
            return
        if self.state.get("original") is None:
            messagebox.showwarning("No Signal", "Generate a signal first.")
            return

        speed = self._speed_var.get()
        coefficients = self.state["filter_result"].coefficients
        signal = self.state.get("noisy", self.state["original"])

        try:
            ensure_sampling_rate(self.state["filter_result"], self.state["fs"])
            from core.animations import FIRTapAnimation
            FIRTapAnimation(coefficients, signal[:200], speed=speed).run(self)
        except Exception as ex:
            messagebox.showerror("Animation Error", str(ex))

    def _open_flow_animation(self):
        """Launch signal flow animation in a new window."""
        if self.state.get("original") is None:
            messagebox.showwarning("No Signal", "Generate and filter a signal first.")
            return
        if self.state.get("filtered") is None:
            messagebox.showwarning("No Filtered Signal",
                                   "Run filtering before the flow animation.")
            return

        t = self.state["t"]
        original = self.state["original"]
        noisy = self.state.get("noisy", original)
        filtered = self.state["filtered"]

        try:
            from core.animations import SignalFlowAnimation
            SignalFlowAnimation(t, original, noisy, filtered).run(self)
        except Exception as ex:
            messagebox.showerror("Animation Error", str(ex))
