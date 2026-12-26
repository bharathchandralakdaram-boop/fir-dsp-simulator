"""
gui/frequency_analysis.py
Comprehensive frequency domain analysis: FFT, PSD, Spectrogram, Group Delay.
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
from core.frequency_tools import (compute_fft, compute_power_spectrum,
                                   compute_spectrogram, compute_group_delay)


class FrequencyAnalysisPage(tk.Frame):
    def __init__(self, parent, app_state: dict):
        super().__init__(parent, bg=C_BG)
        self.state = app_state
        self._build()

    def _build(self):
        tk.Label(self, text="📊  Frequency Analysis",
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
        ctrl = card_frame(parent, width=240)
        ctrl.grid(row=0, column=0, sticky="nsew", padx=(10, 6), pady=4)
        ctrl.pack_propagate(False)

        section_header(ctrl, "Analysis Options").pack(
            anchor="w", padx=12, pady=(12, 4))
        separator(ctrl).pack(fill="x", padx=12, pady=(0, 8))

        tk.Label(ctrl, text="Signal Source", font=FONT_SMALL,
                 fg=C_TEXT_DIM, bg=C_CARD).pack(anchor="w", padx=12)
        self._source = ttk.Combobox(ctrl,
                                     values=["Original", "Noisy", "Filtered"],
                                     state="readonly", width=22)
        self._source.set("Original")
        self._source.pack(padx=12, pady=(2, 8), fill="x")

        separator(ctrl).pack(fill="x", padx=12, pady=4)

        analyses = [
            ("FFT Spectrum",     self._plot_fft),
            ("Power Spectrum",   self._plot_psd),
            ("Spectrogram",      self._plot_spectro),
            ("Group Delay",      self._plot_group_delay),
            ("All (Grid)",       self._plot_all),
        ]

        for label, cmd in analyses:
            ttk.Button(ctrl, text=label, bootstyle="info outline",
                       width=22, command=cmd).pack(padx=12, pady=3)

        separator(ctrl).pack(fill="x", padx=12, pady=6)
        self._status = tk.Label(ctrl, text="Ready", font=FONT_SMALL,
                                 fg=C_GREEN, bg=C_CARD, wraplength=220)
        self._status.pack(padx=12, pady=6)

    def _build_display(self, parent):
        self._display = tk.Frame(parent, bg=C_BG)
        self._display.grid(row=0, column=1, sticky="nsew",
                           padx=(0, 10), pady=4)
        tk.Label(self._display,
                 text="Select an analysis to view frequency plots",
                 font=FONT_BODY, fg=C_TEXT_DIM, bg=C_BG).pack(expand=True)

    def _get_signal(self):
        src = self._source.get().lower()
        sig_map = {
            "original": self.state.get("original"),
            "noisy":    self.state.get("noisy"),
            "filtered": self.state.get("filtered"),
        }
        sig = sig_map.get(src)
        if sig is None:
            raise ValueError(f"'{self._source.get()}' signal not available in state.")
        return sig

    def _embed(self, fig):
        for w in self._display.winfo_children():
            w.destroy()
        canvas = FigureCanvasTkAgg(fig, master=self._display)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar = NavigationToolbar2Tk(canvas, self._display)
        toolbar.update()
        toolbar.configure(background=C_BG)
        plt.close(fig)

    def _plot_fft(self):
        try:
            sig = self._get_signal()
            fs = self.state.get("fs", 1000.0)
            freqs, mag = compute_fft(sig, fs)
            from core.plotting import make_fft_figure
            fig = make_fft_figure(freqs, mag, f"FFT – {self._source.get()} Signal")
            self._embed(fig)
            self._status.configure(text="✔ FFT complete", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _plot_psd(self):
        try:
            sig = self._get_signal()
            fs = self.state.get("fs", 1000.0)
            freqs, psd = compute_power_spectrum(sig, fs)
            fig, ax = plt.subplots(figsize=(9, 4), dpi=95)
            fig.patch.set_facecolor(C_BG)
            ax.set_facecolor("#161b22")
            ax.semilogy(freqs, psd, color=C_PURPLE, linewidth=1.3)
            ax.fill_between(freqs, psd, alpha=0.15, color=C_PURPLE)
            ax.set_title(f"Power Spectral Density – {self._source.get()}",
                         color=C_TEXT, fontsize=11, fontweight='bold')
            ax.set_xlabel("Frequency (Hz)", color=C_TEXT_DIM)
            ax.set_ylabel("PSD (V²/Hz)", color=C_TEXT_DIM)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            ax.grid(True, color=C_BORDER, linewidth=0.4, alpha=0.7)
            fig.tight_layout()
            self._embed(fig)
            self._status.configure(text="✔ PSD computed", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _plot_spectro(self):
        try:
            sig = self._get_signal()
            fs = self.state.get("fs", 1000.0)
            f, t, Sxx = compute_spectrogram(sig, fs)
            fig, ax = plt.subplots(figsize=(9, 4), dpi=95)
            fig.patch.set_facecolor(C_BG)
            ax.set_facecolor("#161b22")
            im = ax.pcolormesh(t, f, Sxx, shading='gouraud', cmap='inferno')
            cb = fig.colorbar(im, ax=ax)
            cb.set_label("Power (dB)", color=C_TEXT_DIM)
            cb.ax.yaxis.set_tick_params(color=C_TEXT_DIM)
            plt.setp(cb.ax.yaxis.get_ticklabels(), color=C_TEXT_DIM)
            ax.set_title(f"Spectrogram – {self._source.get()}",
                         color=C_TEXT, fontsize=11, fontweight='bold')
            ax.set_xlabel("Time (s)", color=C_TEXT_DIM)
            ax.set_ylabel("Frequency (Hz)", color=C_TEXT_DIM)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            fig.tight_layout()
            self._embed(fig)
            self._status.configure(text="✔ Spectrogram ready", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _plot_group_delay(self):
        try:
            fr = self.state.get("filter_result")
            if fr is None:
                messagebox.showwarning("No Filter", "Design a filter first.")
                return
            fs = self.state.get("fs", 1000.0)
            freqs, gd = compute_group_delay(fr.coefficients, fs)
            fig, ax = plt.subplots(figsize=(9, 4), dpi=95)
            fig.patch.set_facecolor(C_BG)
            ax.set_facecolor("#161b22")
            ax.plot(freqs, gd, color=C_GREEN, linewidth=1.3)
            ax.set_title("Group Delay", color=C_TEXT, fontsize=11, fontweight='bold')
            ax.set_xlabel("Frequency (Hz)", color=C_TEXT_DIM)
            ax.set_ylabel("Group Delay (samples)", color=C_TEXT_DIM)
            ax.tick_params(colors=C_TEXT_DIM, labelsize=8)
            for sp in ax.spines.values():
                sp.set_edgecolor(C_BORDER)
            ax.grid(True, color=C_BORDER, linewidth=0.4, alpha=0.7)
            fig.tight_layout()
            self._embed(fig)
            self._status.configure(text="✔ Group delay ready", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _plot_all(self):
        try:
            sig = self._get_signal()
            fs = self.state.get("fs", 1000.0)
            fr = self.state.get("filter_result")

            fig, axes = plt.subplots(2, 2, figsize=(12, 7), dpi=95)
            fig.patch.set_facecolor(C_BG)
            axes = axes.flatten()

            # FFT
            freqs_fft, mag = compute_fft(sig, fs)
            axes[0].plot(freqs_fft, mag, color=C_ACCENT, linewidth=1.2)
            axes[0].set_title("FFT Spectrum", color=C_TEXT, fontsize=9, fontweight='bold')
            axes[0].fill_between(freqs_fft, 0, mag, alpha=0.15, color=C_ACCENT)

            # PSD
            freqs_psd, psd = compute_power_spectrum(sig, fs)
            axes[1].semilogy(freqs_psd, psd, color=C_PURPLE, linewidth=1.2)
            axes[1].set_title("Power Spectral Density", color=C_TEXT, fontsize=9, fontweight='bold')

            # Spectrogram
            f_s, t_s, Sxx = compute_spectrogram(sig, fs)
            axes[2].pcolormesh(t_s, f_s, Sxx, shading='gouraud', cmap='magma')
            axes[2].set_title("Spectrogram", color=C_TEXT, fontsize=9, fontweight='bold')

            # Group delay or frequency response
            if fr is not None:
                axes[3].plot(fr.w, fr.magnitude_db, color=C_GREEN, linewidth=1.2)
                axes[3].set_title("Filter Magnitude Response", color=C_TEXT, fontsize=9, fontweight='bold')
                axes[3].set_ylim(-100, 5)
            else:
                axes[3].plot(freqs_fft, 20 * np.log10(np.maximum(mag, 1e-10)),
                             color=C_GREEN, linewidth=1.2)
                axes[3].set_title("Spectrum (dB)", color=C_TEXT, fontsize=9, fontweight='bold')

            for ax in axes:
                ax.set_facecolor("#161b22")
                ax.tick_params(colors=C_TEXT_DIM, labelsize=7)
                for sp in ax.spines.values():
                    sp.set_edgecolor(C_BORDER)
                ax.grid(True, color=C_BORDER, linewidth=0.4, alpha=0.6)
                ax.xaxis.label.set_color(C_TEXT_DIM)
                ax.yaxis.label.set_color(C_TEXT_DIM)

            fig.tight_layout(pad=1.2)
            self._embed(fig)
            self._status.configure(text="✔ All analyses complete", fg=C_GREEN)
        except Exception as ex:
            messagebox.showerror("Error", str(ex))
