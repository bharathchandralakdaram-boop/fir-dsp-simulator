"""
gui/report_export.py
Export panel – PDF report, CSV data export, PNG graph export.
KL University Hyderabad – ECE Mini Project
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import os, csv, datetime
import numpy as np
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

from gui.style import *


class ReportExportPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._build()

    def _build(self):
        tk.Label(self, text="📄  Export Report & Data",
                 font=FONT_TITLE, fg=C_ACCENT, bg=C_BG).pack(
                     anchor="w", padx=20, pady=(14, 2))
        separator(self, C_ACCENT).pack(fill="x", padx=20, pady=(0, 10))

        # Main scrollable container
        canvas = tk.Canvas(self, bg=C_BG, highlightthickness=0)
        vsb = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True)

        inner = tk.Frame(canvas, bg=C_BG)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _on_inner(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
        inner.bind("<Configure>", _on_inner)
        canvas.bind("<Configure>",
                    lambda e: canvas.itemconfig(win_id, width=e.width))

        self._build_pdf_section(inner)
        self._build_csv_section(inner)
        self._build_png_section(inner)
        self._build_log(inner)

    # ── PDF Export ─────────────────────────────────────────────────────────────
    def _build_pdf_section(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "📑  PDF Report").pack(anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_ACCENT).pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(frm,
                 text="Generate a comprehensive professional PDF report containing:\n"
                      "  • Project details and team information\n"
                      "  • Filter design parameters\n"
                      "  • Performance metrics (SNR, MSE, RMSE, Error Power Reduction)\n"
                      "  • Frequency response, signal comparison, and window comparison graphs\n"
                      "  • Conclusion and analysis",
                 font=FONT_BODY, fg=C_TEXT, bg=C_CARD,
                 justify="left").pack(anchor="w", padx=16, pady=(0, 8))

        btn_row = tk.Frame(frm, bg=C_CARD)
        btn_row.pack(fill="x", padx=16, pady=(0, 12))

        ttk.Button(btn_row, text="📄  Export PDF Report",
                   bootstyle="primary", width=24,
                   command=self._export_pdf).pack(side="left", padx=4)
        ttk.Button(btn_row, text="📂  Choose Output Folder",
                   bootstyle="secondary outline", width=24,
                   command=self._pick_pdf_path).pack(side="left", padx=4)

        self._pdf_path_var = tk.StringVar(value=os.path.join(
            os.path.expanduser("~"), "FIR_Report.pdf"))
        tk.Label(frm, textvariable=self._pdf_path_var,
                 font=FONT_MONO, fg=C_TEXT_DIM, bg=C_CARD).pack(
                     anchor="w", padx=16, pady=(0, 10))

    def _pick_pdf_path(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="FIR_Filter_Report.pdf",
            title="Save PDF Report As")
        if path:
            self._pdf_path_var.set(path)

    def _export_pdf(self):
        try:
            from reports.pdf_report import generate_pdf
            from core.fir_filters import FIRFilterDesigner

            # Gather window comparison results if filter is available
            window_results = None
            fr = self.state.get("filter_result")
            if fr:
                designer = FIRFilterDesigner()
                window_results = designer.compare_windows(fr.spec)

            # Gather metrics if available
            metrics_dict = None
            if (fr and self.state.get("original") is not None
                    and self.state.get("filtered") is not None):
                from core.metrics import evaluate_filter, ensure_sampling_rate
                ensure_sampling_rate(fr, self.state["fs"])
                m = evaluate_filter(
                    self.state["original"],
                    self.state.get("noisy", self.state["original"]),
                    self.state["filtered"],
                    fr)
                metrics_dict = m.to_dict()

            path = self._pdf_path_var.get()
            generate_pdf(path, self.state, metrics_dict, window_results)
            self._log(f"✔ PDF saved: {path}", C_GREEN)
            messagebox.showinfo("PDF Exported", f"Report saved to:\n{path}")
        except Exception as ex:
            self._log(f"✗ PDF error: {ex}", C_RED)
            messagebox.showerror("PDF Error", str(ex))

    # ── CSV Export ─────────────────────────────────────────────────────────────
    def _build_csv_section(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "📊  CSV Data Export").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_GREEN).pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(frm,
                 text="Export raw numeric data as CSV files:\n"
                      "  • Signal data (t, original, noisy, filtered)\n"
                      "  • Filter coefficients\n"
                      "  • Frequency response data (w, magnitude, phase, group delay)\n"
                      "  • Performance metrics summary",
                 font=FONT_BODY, fg=C_TEXT, bg=C_CARD,
                 justify="left").pack(anchor="w", padx=16, pady=(0, 8))

        btn_row = tk.Frame(frm, bg=C_CARD)
        btn_row.pack(fill="x", padx=16, pady=(0, 12))

        exports = [
            ("Signal Data",      self._export_signals_csv),
            ("Coefficients",     self._export_coeffs_csv),
            ("Freq Response",    self._export_freqresp_csv),
            ("Metrics Summary",  self._export_metrics_csv),
        ]
        for label, cmd in exports:
            ttk.Button(btn_row, text=f"💾  {label}",
                       bootstyle="success outline", width=18,
                       command=cmd).pack(side="left", padx=3)

    def _export_signals_csv(self):
        try:
            if self.state.get("t") is None:
                messagebox.showwarning("No Data", "Generate a signal first.")
                return
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv")],
                initialfile="signals.csv")
            if not path:
                return
            t = self.state["t"]
            orig = self.state["original"]
            ensure_sampling_rate(fr, self.state["fs"])
            noisy = self.state.get("noisy", orig)
            filt = self.state.get("filtered", np.zeros_like(orig))
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Time (s)", "Original", "Noisy", "Filtered"])
                for row in zip(t, orig, noisy, filt):
                    w.writerow([f"{v:.8f}" for v in row])
            self._log(f"✔ Signal CSV saved: {path}", C_GREEN)
        except Exception as ex:
            self._log(f"✗ CSV error: {ex}", C_RED)
            messagebox.showerror("Error", str(ex))

    def _export_coeffs_csv(self):
        try:
            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv")],
                initialfile="coefficients.csv")
            if not path:
                return
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Index", "h[n]"])
                for i, c in enumerate(fr.coefficients):
                    w.writerow([i, f"{c:.12f}"])
            self._log(f"✔ Coefficients CSV saved: {path}", C_GREEN)
        except Exception as ex:
            self._log(f"✗ CSV error: {ex}", C_RED)
            messagebox.showerror("Error", str(ex))

    def _export_freqresp_csv(self):
        try:
            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv")],
                initialfile="freq_response.csv")
            if not path:
                return
            gd = fr.group_delay
            if len(gd) != len(fr.w):
                gd = np.interp(np.linspace(0, 1, len(fr.w)),
                               np.linspace(0, 1, len(gd)), gd)
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Frequency (Hz)", "Magnitude (dB)",
                            "Phase (deg)", "Group Delay (samples)"])
                for row in zip(fr.w, fr.magnitude_db, fr.phase_deg, gd):
                    w.writerow([f"{v:.8f}" for v in row])
            self._log(f"✔ Freq response CSV saved: {path}", C_GREEN)
        except Exception as ex:
            self._log(f"✗ CSV error: {ex}", C_RED)
            messagebox.showerror("Error", str(ex))

    def _export_metrics_csv(self):
        try:
            fr = self.state.get("filter_result")
            orig = self.state.get("original")
            if fr is None or orig is None:
                messagebox.showwarning("No Data",
                                       "Generate signal & design filter first.")
                return
            path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv")],
                initialfile="metrics_summary.csv")
            if not path:
                return

            from core.metrics import evaluate_filter, ensure_sampling_rate
            ensure_sampling_rate(fr, self.state["fs"])
            noisy = self.state.get("noisy", orig)
            filt = self.state.get("filtered")
            if filt is None:
                from scipy.signal import lfilter
                filt = lfilter(fr.coefficients, [1.0], noisy)
            m = evaluate_filter(orig, noisy, filt, fr)
            mdict = m.to_dict()

            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Metric", "Value"])
                for k, v in mdict.items():
                    w.writerow([k, v])
                w.writerow(["Filter Type",   fr.spec.filter_type])
                w.writerow(["Window",        fr.spec.window])
                w.writerow(["Filter Order",  fr.spec.order])
                w.writerow(["Sampling Freq", fr.spec.fs])
                w.writerow(["Cutoff Freq",   fr.spec.cutoff])
                w.writerow(["Report Time",
                            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            self._log(f"✔ Metrics CSV saved: {path}", C_GREEN)
        except Exception as ex:
            self._log(f"✗ CSV error: {ex}", C_RED)
            messagebox.showerror("Error", str(ex))

    # ── PNG Export ─────────────────────────────────────────────────────────────
    def _build_png_section(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "🖼️  PNG Graph Export").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_PURPLE).pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(frm,
                 text="Export high-resolution PNG images of all plots:\n"
                      "  • Signal comparison (original / noisy / filtered)\n"
                      "  • Frequency response (magnitude, phase, group delay)\n"
                      "  • Impulse and step response\n"
                      "  • Window comparison charts",
                 font=FONT_BODY, fg=C_TEXT, bg=C_CARD,
                 justify="left").pack(anchor="w", padx=16, pady=(0, 8))

        btn_row = tk.Frame(frm, bg=C_CARD)
        btn_row.pack(fill="x", padx=16, pady=(0, 12))

        plots = [
            ("Signal Plots",    self._export_signal_png),
            ("Freq Response",   self._export_freqresp_png),
            ("Impulse/Step",    self._export_impulse_png),
            ("Window Comp.",    self._export_window_png),
            ("Export All",      self._export_all_png),
        ]
        for label, cmd in plots:
            ttk.Button(btn_row, text=f"🖼  {label}",
                       bootstyle="info outline", width=16,
                       command=cmd).pack(side="left", padx=3)

    def _save_fig(self, fig, filename_hint: str):
        """Ask user for a path and save the figure as PNG."""
        import matplotlib.pyplot as plt
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png")],
            initialfile=filename_hint)
        if path:
            fig.savefig(path, dpi=150, bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            self._log(f"✔ PNG saved: {path}", C_GREEN)
        plt.close(fig)

    def _export_signal_png(self):
        try:
            t    = self.state.get("t")
            orig = self.state.get("original")
            if t is None or orig is None:
                messagebox.showwarning("No Data", "Generate a signal first.")
                return
            from core.plotting import make_signal_figure
            fig = make_signal_figure(t, orig,
                                     self.state.get("noisy"),
                                     self.state.get("filtered"))
            self._save_fig(fig, "signal_comparison.png")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _export_freqresp_png(self):
        try:
            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return
            from core.plotting import make_frequency_response_figure
            fig = make_frequency_response_figure(
                fr.w, fr.magnitude_db, fr.phase_deg, fr.group_delay)
            self._save_fig(fig, "freq_response.png")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _export_impulse_png(self):
        try:
            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return
            from core.plotting import make_impulse_step_figure
            fig = make_impulse_step_figure(fr.impulse_response, fr.step_response)
            self._save_fig(fig, "impulse_step_response.png")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _export_window_png(self):
        try:
            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return
            from core.fir_filters import FIRFilterDesigner
            from core.plotting import make_window_comparison_figure
            designer = FIRFilterDesigner()
            results = designer.compare_windows(fr.spec)
            fig = make_window_comparison_figure(results)
            self._save_fig(fig, "window_comparison.png")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _export_all_png(self):
        """Export all available plots to a user-chosen directory."""
        try:
            folder = filedialog.askdirectory(title="Select Output Folder")
            if not folder:
                return

            import matplotlib.pyplot as plt

            fr   = self.state.get("filter_result")
            t    = self.state.get("t")
            orig = self.state.get("original")
            saved = []

            if t is not None and orig is not None:
                from core.plotting import make_signal_figure
                fig = make_signal_figure(t, orig,
                                         self.state.get("noisy"),
                                         self.state.get("filtered"))
                p = os.path.join(folder, "signal_comparison.png")
                fig.savefig(p, dpi=150, bbox_inches="tight",
                            facecolor=fig.get_facecolor())
                plt.close(fig)
                saved.append(p)

            if fr:
                from core.plotting import (make_frequency_response_figure,
                                            make_impulse_step_figure,
                                            make_window_comparison_figure)
                from core.fir_filters import FIRFilterDesigner

                fig = make_frequency_response_figure(
                    fr.w, fr.magnitude_db, fr.phase_deg, fr.group_delay)
                p = os.path.join(folder, "freq_response.png")
                fig.savefig(p, dpi=150, bbox_inches="tight",
                            facecolor=fig.get_facecolor())
                plt.close(fig)
                saved.append(p)

                fig = make_impulse_step_figure(
                    fr.impulse_response, fr.step_response)
                p = os.path.join(folder, "impulse_step.png")
                fig.savefig(p, dpi=150, bbox_inches="tight",
                            facecolor=fig.get_facecolor())
                plt.close(fig)
                saved.append(p)

                designer = FIRFilterDesigner()
                results = designer.compare_windows(fr.spec)
                fig = make_window_comparison_figure(results)
                p = os.path.join(folder, "window_comparison.png")
                fig.savefig(p, dpi=150, bbox_inches="tight",
                            facecolor=fig.get_facecolor())
                plt.close(fig)
                saved.append(p)

            self._log(f"✔ Exported {len(saved)} PNG(s) to: {folder}", C_GREEN)
            messagebox.showinfo("Export Complete",
                                f"Saved {len(saved)} image(s) to:\n{folder}")
        except Exception as ex:
            self._log(f"✗ PNG error: {ex}", C_RED)
            messagebox.showerror("Error", str(ex))

    # ── Activity Log ───────────────────────────────────────────────────────────
    def _build_log(self, parent):
        frm = card_frame(parent)
        frm.pack(fill="x", padx=20, pady=8)

        section_header(frm, "📋  Activity Log").pack(
            anchor="w", padx=16, pady=(12, 4))
        separator(frm, C_BORDER).pack(fill="x", padx=16, pady=(0, 6))

        log_frame, self._log_text = make_scrolled_text(frm, height=8)
        log_frame.pack(fill="x", padx=16, pady=(0, 12))

        ttk.Button(frm, text="🗑  Clear Log",
                   bootstyle="secondary outline",
                   command=lambda: self._log_text.delete("1.0", "end")).pack(
                       anchor="e", padx=16, pady=(0, 8))

    def _log(self, msg: str, color: str = C_TEXT):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}]  {msg}\n"
        self._log_text.configure(state="normal")
        self._log_text.insert("end", line)
        self._log_text.see("end")
