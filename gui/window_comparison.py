"""
gui/window_comparison.py
Compare all four window functions: Hanning, Hamming, Blackman, Kaiser.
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
from core.fir_filters import (FIRFilterDesigner, FIRFilterSpec,
                               WINDOW_NAMES, WINDOW_LABELS, FILTER_LABELS)
from core.plotting import make_window_comparison_figure
from core.metrics import format_metric


class WindowComparisonPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._designer = FIRFilterDesigner()
        self._results = None
        self._build()

    def _build(self):
        tk.Label(self, text="🪟  Window Function Comparison",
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

        section_header(ctrl, "Comparison Parameters").pack(
            anchor="w", padx=12, pady=(12, 4))
        separator(ctrl).pack(fill="x", padx=12, pady=(0, 8))

        tk.Label(ctrl, text="Filter Type", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._ftype = ttk.Combobox(ctrl, values=FILTER_LABELS,
                                    state="readonly", width=22)
        self._ftype.set("Low Pass")
        self._ftype.pack(padx=12, pady=(2, 8), fill="x")

        params = [
            ("Sampling Freq (Hz)", "1000"),
            ("Cutoff Freq (Hz)", "100"),
            ("High Cutoff (Hz)", "200"),
            ("Filter Order", "64"),
            ("Kaiser Beta", "8.6"),
        ]
        self._entries = {}
        for label, default in params:
            tk.Label(ctrl, text=label, font=FONT_SMALL,
                     fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
            e = ttk.Entry(ctrl, width=22)
            e.insert(0, default)
            e.pack(padx=12, pady=(2, 6), fill="x")
            self._entries[label] = e

        separator(ctrl).pack(fill="x", padx=12, pady=6)
        ttk.Button(ctrl, text="▶  Compare Windows",
                   bootstyle="primary", width=22,
                   command=self._compare).pack(padx=12, pady=4)
        ttk.Button(ctrl, text="📊  Detailed Charts",
                   bootstyle="info outline", width=22,
                   command=self._show_details).pack(padx=12, pady=4)

        self._status = tk.Label(ctrl, text="Ready", font=FONT_SMALL,
                                 fg=C_GREEN, bg=C_CARD, wraplength=230)
        self._status.pack(padx=12, pady=6)

    def _build_display(self, parent):
        self._nb = ttk.Notebook(parent, bootstyle="dark")
        self._nb.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=4)

        self._tab_chart = tk.Frame(self._nb, bg=C_BG)
        self._tab_table = tk.Frame(self._nb, bg=C_BG)
        self._tab_window_shapes = tk.Frame(self._nb, bg=C_BG)

        self._nb.add(self._tab_chart, text=" Comparison Chart ")
        self._nb.add(self._tab_table, text=" Metrics Table ")
        self._nb.add(self._tab_window_shapes, text=" Window Shapes ")

        for tab in (self._tab_chart, self._tab_table, self._tab_window_shapes):
            tk.Label(tab, text="Run comparison to view results",
                     font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack(expand=True)

    def _get_spec(self) -> FIRFilterSpec:
        ftype_map = {
            "Low Pass": "lowpass", "High Pass": "highpass",
            "Band Pass": "bandpass", "Band Stop": "bandstop"
        }
        return FIRFilterSpec(
            filter_type=ftype_map[self._ftype.get()],
            window="hamming",
            fs=float(self._entries["Sampling Freq (Hz)"].get()),
            cutoff=float(self._entries["Cutoff Freq (Hz)"].get()),
            cutoff_high=float(self._entries["High Cutoff (Hz)"].get()),
            order=int(self._entries["Filter Order"].get()),
            kaiser_beta=float(self._entries["Kaiser Beta"].get()),
        )

    def _compare(self):
        try:
            spec = self._get_spec()
            self._results = self._designer.compare_windows(spec)
            self._plot_comparison()
            self._populate_table()
            self._plot_window_shapes()
            self._status.configure(text="✔ Comparison complete", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))
            self._status.configure(text=f"✗ {ex}", fg=C_RED)

    def _plot_comparison(self):
        for w in self._tab_chart.winfo_children():
            w.destroy()
        fig = make_window_comparison_figure(self._results)
        canvas = FigureCanvasTkAgg(fig, master=self._tab_chart)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        NavigationToolbar2Tk(canvas, self._tab_chart).update()
        plt.close(fig)

    def _populate_table(self):
        for w in self._tab_table.winfo_children():
            w.destroy()

        frm = tk.Frame(self._tab_table, bg=C_BG)
        frm.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("Window", "Passband Ripple (dB)", "Stopband Atten (dB)",
                "Design Time (ms)", "# Taps", "Rank")
        tree = ttk.Treeview(frm, columns=cols, show="headings",
                            height=8, bootstyle="dark")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center")

        # rank by stopband attenuation (higher is better)
        sorted_wins = sorted(self._results.items(),
                             key=lambda kv: kv[1].stopband_atten_db if np.isfinite(kv[1].stopband_atten_db) else -np.inf,
                             reverse=True)
        colors_rank = [C_GREEN, C_ACCENT, C_ORANGE, C_RED]

        for rank, (name, result) in enumerate(sorted_wins, 1):
            tree.insert("", "end", values=(
                name.capitalize(),
                format_metric(result.passband_ripple_db, 4),
                format_metric(result.stopband_atten_db),
                f"{result.design_time_ms:.3f}",
                len(result.coefficients),
                f"#{rank}" if np.isfinite(result.stopband_atten_db) else "N/A",
            ))

        tree.pack(fill="both", expand=True)

        # Highlight best
        best_name = sorted_wins[0][0].capitalize() if np.isfinite(sorted_wins[0][1].stopband_atten_db) else "N/A"
        best_val = sorted_wins[0][1].stopband_atten_db
        tk.Label(frm,
                 text=f"🏆  Best Window: {best_name}  |  "
                      f"Stopband Attenuation: {format_metric(best_val, 2, ' dB')}",
                 font=("Segoe UI", 11, "bold"), fg=C_GREEN, bg=C_BG).pack(pady=8)

    def _plot_window_shapes(self):
        for w in self._tab_window_shapes.winfo_children():
            w.destroy()

        import scipy.signal
        N = 65
        windows = {
            "hann":     scipy.signal.windows.hann(N),
            "hamming":  scipy.signal.windows.hamming(N),
            "blackman": scipy.signal.windows.blackman(N),
            "kaiser":   scipy.signal.windows.kaiser(N, 8.6),
        }
        colors = [C_ACCENT, C_GREEN, C_ORANGE, C_PURPLE]

        fig, ax = plt.subplots(figsize=(9, 4), dpi=95)
        fig.patch.set_facecolor(C_BG)
        ax.set_facecolor("#161b22")

        for (name, win), clr in zip(windows.items(), colors):
            ax.plot(win, label=name.capitalize(), color=clr, linewidth=1.5)

        ax.set_title("Window Function Shapes  (N=65)", color=C_TEXT,
                     fontsize=11, fontweight='bold')
        ax.set_xlabel("Sample Index", color=C_TEXT_DIM)
        ax.set_ylabel("Amplitude", color=C_TEXT_DIM)
        ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
        for sp in ax.spines.values():
            sp.set_edgecolor(C_BORDER)
        ax.grid(True, color=C_BORDER, linewidth=0.4, alpha=0.6)
        ax.legend(fontsize=10, facecolor="#161b22", labelcolor=C_TEXT)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self._tab_window_shapes)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        NavigationToolbar2Tk(canvas, self._tab_window_shapes).update()
        plt.close(fig)

    def _show_details(self):
        if self._results is None:
            messagebox.showwarning("No Results", "Run comparison first.")
            return
        self._plot_detailed_charts()

    def _plot_detailed_charts(self):
        for w in self._tab_chart.winfo_children():
            w.destroy()

        colors = [C_ACCENT, C_GREEN, C_ORANGE, C_PURPLE]
        fig, axes = plt.subplots(2, 2, figsize=(12, 7), dpi=95)
        fig.patch.set_facecolor(C_BG)
        axes = axes.flatten()

        for i, (name, result) in enumerate(self._results.items()):
            clr = colors[i]
            # Magnitude
            axes[0].plot(result.w, result.magnitude_db,
                         label=name.capitalize(), color=clr, linewidth=1.3)
            # Phase
            axes[1].plot(result.w, result.phase_deg,
                         label=name.capitalize(), color=clr, linewidth=1.0)
            # Impulse response (all samples)
            h = result.impulse_response
            axes[2].plot(h, label=name.capitalize(), color=clr,
                         linewidth=1.0, alpha=0.85)

        # Group delay bar
        gd_avgs = [(len(r.coefficients)-1)/2 for r in self._results.values()]
        names = [n.capitalize() for n in self._results.keys()]
        axes[3].bar(names, gd_avgs, color=colors[:len(names)], alpha=0.8)

        titles = ["Magnitude Response (dB)", "Phase Response (°)",
                  "Impulse Response", "Nominal Group Delay (samples)"]
        for ax, title in zip(axes, titles):
            ax.set_facecolor("#161b22")
            ax.set_title(title, color=C_TEXT, fontsize=9, fontweight='bold')
            ax.tick_params(colors=C_TEXT_DIM, labelsize=7)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            ax.grid(True, color=C_BORDER, linewidth=0.4, alpha=0.6)
            if title != "Nominal Group Delay (samples)":
                ax.legend(fontsize=8, facecolor="#161b22", labelcolor=C_TEXT)

        axes[0].set_ylim(-110, 5)
        fig.tight_layout(pad=1.2)

        canvas = FigureCanvasTkAgg(fig, master=self._tab_chart)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        NavigationToolbar2Tk(canvas, self._tab_chart).update()
        plt.close(fig)
