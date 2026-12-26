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
from core.metrics import evaluate_filter, ensure_sampling_rate, format_metric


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

            ensure_sampling_rate(fr, self.state["fs"])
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
                ensure_sampling_rate(fr0, fs)
                base_spec = fr0.spec
            else:
                base_spec = FIRFilterSpec(fs=fs, cutoff=min(100, fs / 4))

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
            ("SNR Before", format_metric(m.snr_before, 1, ' dB'), C_ORANGE),
            ("SNR After",  format_metric(m.snr_after, 1, ' dB'),  C_GREEN),
            ("Error Red.", format_metric(m.noise_reduction_pct, 1, '%'), C_GREEN),
            ("MSE",        format_metric(m.mse, 5, ''), C_ACCENT),
            ("RMSE",       format_metric(m.rmse, 5, ''), C_ACCENT),
            ("Stopband",   format_metric(m.stopband_atten_db, 1, ' dB'), C_PURPLE),
            ("Design T.",  format_metric(m.design_time_ms, 2, ' ms'), C_TEXT_DIM),
        ]
        for title, value, color in kpis:
            kpi_card(row, title, value, color, 130).pack(
                side="left", padx=6, pady=4)

    def _show_benchmark_kpis(self):
        for w in self._kpi_row.winfo_children():
            w.destroy()
        section_header(self._kpi_row, "Benchmark KPIs – All Windows").pack(
            anchor="w", pady=(4, 8))

        # Best window by minimum aligned MSE
        eligible = [(w, m) for w, m in self._all_metrics.items() if np.isfinite(m.mse)]
        best = min(eligible, key=lambda kv: kv[1].mse) if eligible else None
        kpi_card(self._kpi_row, "🏆 Best Window",
                 best[0].capitalize() if best else "N/A", C_GREEN, 180).pack(
                     side="left", padx=8, pady=4)

        for win, m in self._all_metrics.items():
            col_frame = tk.Frame(self._kpi_row, bg=C_BG)
            col_frame.pack(side="left", padx=6)
            tk.Label(col_frame, text=win.capitalize(), font=FONT_SUB,
                     fg=C_ACCENT, bg=C_BG).pack()
            for title, val, clr in [
                ("SNR After", format_metric(m.snr_after, 1, ' dB'), C_GREEN),
                ("Error Red.", format_metric(m.noise_reduction_pct, 1, '%'), C_ORANGE),
                ("Stopband",  format_metric(m.stopband_atten_db, 1, ' dB'), C_PURPLE),
            ]:
                kpi_card(col_frame, title, val, clr, 110).pack(pady=2)

    # ── Charts ─────────────────────────────────────────────────────────────────
    def _show_state_chart(self, m, fr):
        for w in self._chart_frame.winfo_children():
            w.destroy()

        categories = ["SNR Improvement", "Error Power Reduction %",
                      "Passband Ripple", "Stopband Atten"]
        values = [
            m.snr_after - m.snr_before,
            m.noise_reduction_pct,
            m.passband_ripple_db,
            m.stopband_atten_db,
        ]
        colors = [C_GREEN, C_GREEN, C_ORANGE, C_PURPLE]

        fig, axes = plt.subplots(1, 4, figsize=(10, 3.5), dpi=95)
        fig.patch.set_facecolor(C_BG)
        units = ["dB", "%", "dB", "dB"]
        for ax, name, val, color, unit in zip(axes, categories, values, colors, units):
            ax.set_facecolor("#161b22")
            height = val if np.isfinite(val) else 0
            ax.bar([0], [height], color=color, width=0.5)
            ax.set_xticks([])
            ax.set_title(name, color=C_TEXT, fontsize=8)
            ax.set_ylabel(unit, color=C_TEXT_DIM, fontsize=8)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
            ax.annotate(format_metric(val), (0, height), color=C_TEXT,
                        ha="center", va="bottom", fontsize=8)
            ax.margins(y=0.15)
            ax.axhline(0, color=C_BORDER, linewidth=0.7)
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
        time_vals  = [self._all_metrics[w].design_time_ms for w in wins]

        fig, axes = plt.subplots(1, 4, figsize=(14, 4), dpi=95)
        fig.patch.set_facecolor(C_BG)

        datasets = [
            (snr_vals,   "SNR After (dB)",        "SNR After Filtering"),
            (noise_vals, "Error Power Reduction (%)",    "Error Power Reduction"),
            (stop_vals,  "Stopband Atten (dB)",    "Stopband Attenuation"),
            (time_vals,  "Time (ms)",              "Design Time"),
        ]

        for ax, (vals, ylabel, title), clr in zip(axes, datasets, colors):
            ax.set_facecolor("#161b22")
            bars = ax.bar(labels, [v if np.isfinite(v) else 0 for v in vals], color=colors, alpha=0.85, width=0.55)
            ax.set_title(title, color=C_TEXT, fontsize=9, fontweight='bold')
            ax.set_ylabel(ylabel, color=C_TEXT_DIM, fontsize=8)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            ax.grid(True, axis='y', color=C_BORDER, linewidth=0.4, alpha=0.6)
            for bar, v in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height(),
                        format_metric(v, 1), ha='center', va='bottom',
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
                "Error Red %", "MSE", "Stopband (dB)", "Time (ms)", "Rank")
        tree = ttk.Treeview(self._table_frame, columns=cols,
                            show="headings", height=5, bootstyle="dark")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=105, anchor="center")

        sorted_m = sorted(self._all_metrics.items(),
                          key=lambda kv: kv[1].mse if np.isfinite(kv[1].mse) else np.inf)
        for rank, (win, m) in enumerate(sorted_m, 1):
            tree.insert("", "end", values=(
                win.capitalize(),
                format_metric(m.snr_before, 2, ''),
                format_metric(m.snr_after, 2, ''),
                format_metric(m.snr_after - m.snr_before),
                format_metric(m.noise_reduction_pct, 2, ''),
                format_metric(m.mse, 6, ''),
                format_metric(m.stopband_atten_db, 2, ''),
                format_metric(m.design_time_ms, 3, ''),
                f"#{rank}" if np.isfinite(m.mse) else "N/A",
            ))
        tree.pack(fill="x", padx=4)

        best = sorted_m[0]
        if not np.isfinite(best[1].mse):
            tk.Label(self._table_frame, text="Signal too short for aligned comparison.",
                     fg=C_TEXT, bg=C_BG).pack(pady=10)
            return
        tk.Label(self._table_frame,
                 text=f"🏆  Best Window: {best[0].capitalize()}  "
                      f"| MSE: {format_metric(best[1].mse, 6)}  "
                      f"| Error reduction: {format_metric(best[1].noise_reduction_pct, 2, '%')}",
                 font=("Segoe UI", 11, "bold"), fg=C_GREEN, bg=C_BG).pack(pady=10)
