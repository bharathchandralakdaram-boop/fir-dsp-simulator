"""
gui/dashboard.py
Performance Dashboard – KPI cards, comparison charts, summary statistics.
KL University Hyderabad – ECE Mini Project
"""

import tkinter as tk
from tkinter import messagebox
import numpy as np
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from gui.style import *
from core.fir_filters import FIRFilterDesigner, FIRFilterSpec, WINDOW_NAMES
from core.signal_utils import compute_snr, compute_mse, compute_rmse
from core.metrics import evaluate_filter


class DashboardPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._designer = FIRFilterDesigner()
        self._all_metrics = {}
        self._build()

    def _build(self):
        tk.Label(self, text="📈  Performance Dashboard",
                 font=FONT_TITLE, fg=C_ACCENT, bg=C_BG).pack(
                     anchor="w", padx=20, pady=(14, 2))
        separator(self, C_ACCENT).pack(fill="x", padx=20, pady=(0, 8))

        # Controls bar
        ctrl = tk.Frame(self, bg=C_BG)
        ctrl.pack(fill="x", padx=20, pady=4)

        ttk.Button(ctrl, text="🔄  Refresh Dashboard",
                   bootstyle="primary",
                   command=self._refresh).pack(side="left", padx=4)
        ttk.Button(ctrl, text="📊  Run Full Benchmark",
                   bootstyle="info outline",
                   command=self._benchmark).pack(side="left", padx=4)

        self._status = tk.Label(ctrl, text="Click Refresh or Benchmark",
                                 font=FONT_SMALL, fg=C_TEXT_DIM, bg=C_BG)
        self._status.pack(side="left", padx=12)

        # Scrollable content area
        canvas = tk.Canvas(self, bg=C_BG, highlightthickness=0)
        vsb = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self._inner = tk.Frame(canvas, bg=C_BG)
        win_id = canvas.create_window((0, 0), window=self._inner, anchor="nw")

        def _resize(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(win_id, width=canvas.winfo_width())

        self._inner.bind("<Configure>", _resize)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(
            win_id, width=e.width))

        self._kpi_row  = tk.Frame(self._inner, bg=C_BG)
        self._kpi_row.pack(fill="x", padx=16, pady=8)

        self._chart_frame = tk.Frame(self._inner, bg=C_BG)
        self._chart_frame.pack(fill="x", padx=16, pady=8)

        self._table_frame = tk.Frame(self._inner, bg=C_BG)
        self._table_frame.pack(fill="x", padx=16, pady=8)

        # Initial placeholder
        tk.Label(self._kpi_row,
                 text="Refresh to load KPI cards",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack()

    def _refresh(self):
        try:
            if self.state.get("original") is None:
                messagebox.showwarning("No Data",
                                       "Generate a signal and design a filter first.")
                return

            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return

            original = self.state["original"]
            noisy    = self.state.get("noisy", original)
            filtered = self.state.get("filtered")
            if filtered is None:
                filtered = self._designer.apply_filter(fr.coefficients, noisy)

            m = evaluate_filter(original, noisy, filtered, fr)
            self._show_kpis(m, fr)
            self._show_state_chart(m, fr)
            self._status.configure(text="✔ Dashboard refreshed", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _benchmark(self):
        """Run all four windows and compare performance."""
        try:
            if self.state.get("original") is None:
                messagebox.showwarning("No Signal",
                                       "Generate a signal first.")
                return

            original = self.state["original"]
            noisy    = self.state.get("noisy", original)
            fs       = self.state.get("fs", 1000.0)

            # Use current filter spec if available, otherwise default
            fr0 = self.state.get("filter_result")
            if fr0:
                base_spec = fr0.spec
            else:
                base_spec = FIRFilterSpec(fs=fs)

            results_map = self._designer.compare_windows(base_spec)

            self._all_metrics = {}
            for win, fr in results_map.items():
                filt = self._designer.apply_filter(fr.coefficients, noisy)
                m = evaluate_filter(original, noisy, filt, fr)
                self._all_metrics[win] = m

            self._show_benchmark_kpis()
            self._show_benchmark_charts()
            self._show_benchmark_table()
            self._status.configure(
                text="✔ Benchmark complete – all four windows evaluated", fg=C_GREEN)

        except Exception as ex:
            messagebox.showerror("Benchmark Error", str(ex))

    # ── KPI Cards ──────────────────────────────────────────────────────────────
    def _show_kpis(self, m, fr):
        for w in self._kpi_row.winfo_children():
            w.destroy()
        section_header(self._kpi_row, "Key Performance Indicators").pack(
            anchor="w", pady=(4, 8))
        row = tk.Frame(self._kpi_row, bg=C_BG)
        row.pack(fill="x")

        kpis = [
            ("SNR Before", f"{m.snr_before:.1f} dB", C_ORANGE),
            ("SNR After",  f"{m.snr_after:.1f} dB",  C_GREEN),
            ("Noise Red.", f"{m.noise_reduction_pct:.1f}%", C_GREEN),
            ("MSE",        f"{m.mse:.5f}", C_ACCENT),
            ("RMSE",       f"{m.rmse:.5f}", C_ACCENT),
            ("Stopband",   f"{m.stopband_atten_db:.1f} dB", C_PURPLE),
            ("Design T.",  f"{m.execution_time_ms:.2f} ms", C_TEXT_DIM),
        ]
        for title, value, color in kpis:
            kpi_card(row, title, value, color, 130).pack(
                side="left", padx=6, pady=4)

    def _show_benchmark_kpis(self):
        for w in self._kpi_row.winfo_children():
            w.destroy()
        section_header(self._kpi_row, "Benchmark KPIs – All Windows").pack(
            anchor="w", pady=(4, 8))

        # Best window by noise reduction
        best = max(self._all_metrics.items(),
                   key=lambda kv: kv[1].noise_reduction_pct)
        kpi_card(self._kpi_row, "🏆 Best Window",
                 best[0].capitalize(), C_GREEN, 180).pack(
                     side="left", padx=8, pady=4)

        for win, m in self._all_metrics.items():
            col_frame = tk.Frame(self._kpi_row, bg=C_BG)
            col_frame.pack(side="left", padx=6)
            tk.Label(col_frame, text=win.capitalize(), font=FONT_SUB,
                     fg=C_ACCENT, bg=C_BG).pack()
            for title, val, clr in [
                ("SNR After", f"{m.snr_after:.1f} dB", C_GREEN),
                ("Noise Red.", f"{m.noise_reduction_pct:.1f}%", C_ORANGE),
                ("Stopband",  f"{m.stopband_atten_db:.1f} dB", C_PURPLE),
            ]:
                kpi_card(col_frame, title, val, clr, 110).pack(pady=2)

    # ── Charts ─────────────────────────────────────────────────────────────────
    def _show_state_chart(self, m, fr):
        for w in self._chart_frame.winfo_children():
            w.destroy()

        categories = ["SNR Improvement", "Noise Reduction %",
                      "Passband Ripple", "Stopband Atten"]
        values = [
            max(0, m.snr_after - m.snr_before),
            max(0, m.noise_reduction_pct),
            min(m.passband_ripple_db, 10),
            min(m.stopband_atten_db, 100),
        ]
        colors = [C_GREEN, C_GREEN, C_ORANGE, C_PURPLE]

        fig, ax = plt.subplots(figsize=(10, 3.5), dpi=95)
        fig.patch.set_facecolor(C_BG)
        ax.set_facecolor("#161b22")
        bars = ax.bar(categories, values, color=colors, alpha=0.85, width=0.5)
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.5, f"{val:.2f}",
                    ha='center', va='bottom', color=C_TEXT, fontsize=9)
        ax.set_title("Current Filter Performance", color=C_TEXT,
                     fontsize=11, fontweight='bold')
        ax.tick_params(colors=C_TEXT_DIM, labelsize=9)
        for sp in ax.spines.values():
            sp.set_edgecolor(C_BORDER)
        ax.grid(True, axis='y', color=C_BORDER, linewidth=0.4, alpha=0.6)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self._chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x")
        plt.close(fig)

    def _show_benchmark_charts(self):
        for w in self._chart_frame.winfo_children():
            w.destroy()

        colors = [C_ACCENT, C_GREEN, C_ORANGE, C_PURPLE]
        wins   = list(self._all_metrics.keys())
        labels = [w.capitalize() for w in wins]

        snr_vals   = [self._all_metrics[w].snr_after for w in wins]
        noise_vals = [self._all_metrics[w].noise_reduction_pct for w in wins]
        stop_vals  = [self._all_metrics[w].stopband_atten_db for w in wins]
        time_vals  = [self._all_metrics[w].execution_time_ms for w in wins]

        fig, axes = plt.subplots(1, 4, figsize=(14, 4), dpi=95)
        fig.patch.set_facecolor(C_BG)

        datasets = [
            (snr_vals,   "SNR After (dB)",        "SNR After Filtering"),
            (noise_vals, "Noise Reduction (%)",    "Noise Reduction"),
            (stop_vals,  "Stopband Atten (dB)",    "Stopband Attenuation"),
            (time_vals,  "Time (ms)",              "Design Time"),
        ]

        for ax, (vals, ylabel, title), clr in zip(axes, datasets, colors):
            ax.set_facecolor("#161b22")
            bars = ax.bar(labels, vals, color=colors, alpha=0.85, width=0.55)
            ax.set_title(title, color=C_TEXT, fontsize=9, fontweight='bold')
            ax.set_ylabel(ylabel, color=C_TEXT_DIM, fontsize=8)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            ax.grid(True, axis='y', color=C_BORDER, linewidth=0.4, alpha=0.6)
            for bar, v in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max(vals) * 0.02,
                        f"{v:.1f}", ha='center', va='bottom',
                        color=C_TEXT, fontsize=7)

        fig.tight_layout(pad=1.5)
        canvas = FigureCanvasTkAgg(fig, master=self._chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x")
        plt.close(fig)

    def _show_benchmark_table(self):
        for w in self._table_frame.winfo_children():
            w.destroy()

        section_header(self._table_frame, "Comprehensive Metrics Table").pack(
            anchor="w", padx=4, pady=(8, 4))
        separator(self._table_frame, C_ACCENT).pack(fill="x", padx=4, pady=(0, 6))

        cols = ("Window", "SNR Before", "SNR After", "SNR Δ",
                "Noise Red %", "MSE", "Stopband (dB)", "Time (ms)", "Rank")
        tree = ttk.Treeview(self._table_frame, columns=cols,
                            show="headings", height=5, bootstyle="dark")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=105, anchor="center")

        sorted_m = sorted(self._all_metrics.items(),
                          key=lambda kv: kv[1].noise_reduction_pct,
                          reverse=True)
        for rank, (win, m) in enumerate(sorted_m, 1):
            tree.insert("", "end", values=(
                win.capitalize(),
                f"{m.snr_before:.2f}",
                f"{m.snr_after:.2f}",
                f"{m.snr_after - m.snr_before:+.2f}",
                f"{m.noise_reduction_pct:.2f}",
                f"{m.mse:.6f}",
                f"{m.stopband_atten_db:.2f}",
                f"{m.execution_time_ms:.3f}",
                f"#{rank}",
            ))
        tree.pack(fill="x", padx=4)

        best = sorted_m[0]
        tk.Label(self._table_frame,
                 text=f"🏆  Best Window: {best[0].capitalize()}  "
                      f"| Noise Reduction: {best[1].noise_reduction_pct:.2f}%  "
                      f"| SNR Gain: {best[1].snr_after - best[1].snr_before:+.2f} dB",
                 font=("Segoe UI", 11, "bold"), fg=C_GREEN, bg=C_BG).pack(pady=10)
