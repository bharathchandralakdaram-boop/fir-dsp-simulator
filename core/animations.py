"""
core/animations.py
FIR Filter convolution and signal flow animations using matplotlib.
KL University Hyderabad – ECE Mini Project
"""

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation

DARK_BG  = "#0d1117"
PANEL_BG = "#161b22"
GRID_CLR = "#30363d"
TEXT_CLR = "#e6edf3"
ACCENT   = "#58a6ff"
GREEN    = "#3fb950"
ORANGE   = "#d29922"
RED      = "#f85149"
PURPLE   = "#bc8cff"


class FIRTapAnimation:
    """
    Visualizes the convolution process of an FIR filter sample-by-sample.
    Shows signal samples sliding through the delay line and being multiplied
    by the coefficients, with their sum forming the output.
    """

    def __init__(self, coefficients: np.ndarray, input_signal: np.ndarray,
                 speed: float = 1.0):
        self.h = coefficients[:min(16, len(coefficients))]  # limit display taps
        self.M = len(self.h)
        self.x = input_signal
        self.N = len(input_signal)
        self.speed = speed
        self.fig = None
        self.anim = None
        self._frame = 0
        self._paused = False

    def _build_figure(self):
        self.fig, axes = plt.subplots(3, 1, figsize=(11, 8))
        self.fig.patch.set_facecolor(DARK_BG)
        self.fig.suptitle("FIR Filter Convolution Animation",
                          color=TEXT_CLR, fontsize=13, fontweight='bold')

        for ax in axes:
            ax.set_facecolor(PANEL_BG)
            ax.tick_params(colors=TEXT_CLR, labelsize=8)
            for sp in ax.spines.values():
                sp.set_edgecolor(GRID_CLR)
            ax.grid(True, color=GRID_CLR, linewidth=0.4, alpha=0.6)

        self.ax_taps, self.ax_products, self.ax_output = axes

        # Tap display
        self.bar_taps = self.ax_taps.bar(range(self.M),
                                          np.zeros(self.M),
                                          color=ACCENT, alpha=0.8)
        self.ax_taps.set_title("Delay Line Contents  (x[n] → x[n-M+1])",
                                color=TEXT_CLR, fontsize=9)
        self.ax_taps.set_xlabel("Tap Index", color=TEXT_CLR)
        self.ax_taps.set_ylabel("Sample Value", color=TEXT_CLR)
        self.ax_taps.set_xlim(-0.5, self.M - 0.5)

        # Product display (coeff × sample)
        self.bar_prod = self.ax_products.bar(range(self.M),
                                              np.zeros(self.M),
                                              color=PURPLE, alpha=0.8)
        self.ax_products.set_title("h[k] × x[n-k]  Products",
                                    color=TEXT_CLR, fontsize=9)
        self.ax_products.set_xlabel("Coefficient Index k", color=TEXT_CLR)
        self.ax_products.set_ylabel("Product Value", color=TEXT_CLR)
        self.ax_products.set_xlim(-0.5, self.M - 0.5)

        # Output accumulation
        self.line_out, = self.ax_output.plot([], [], color=GREEN, linewidth=1.5)
        self.out_values = []
        self.ax_output.set_title("Output Signal y[n]", color=TEXT_CLR, fontsize=9)
        self.ax_output.set_xlabel("Sample n", color=TEXT_CLR)
        self.ax_output.set_ylabel("y[n]", color=TEXT_CLR)
        self.ax_output.set_xlim(0, min(200, self.N))
        sig_max = max(np.max(np.abs(self.x)) * 2, 0.1)
        self.ax_output.set_ylim(-sig_max, sig_max)

        self.frame_text = self.fig.text(0.5, 0.02,
                                         "n = 0  |  y[n] = 0.000",
                                         ha='center', color=TEXT_CLR, fontsize=9)

        plt.tight_layout(rect=[0, 0.04, 1, 0.96])
        return self.fig

    def _animate(self, frame):
        if self._paused:
            return

        n = frame % self.N
        # Build delay line
        delay_line = np.zeros(self.M)
        for k in range(self.M):
            idx = n - k
            if 0 <= idx < self.N:
                delay_line[k] = self.x[idx]

        products = delay_line * self.h
        y_n = float(np.sum(products))
        self.out_values.append(y_n)

        # Update tap bars
        sig_max = max(np.max(np.abs(delay_line)), 0.001)
        self.ax_taps.set_ylim(-sig_max * 1.2, sig_max * 1.2)
        for bar, val in zip(self.bar_taps, delay_line):
            bar.set_height(val)
            bar.set_color(ORANGE if abs(val) == max(np.abs(delay_line)) else ACCENT)

        # Update product bars
        prod_max = max(np.max(np.abs(products)), 0.001)
        self.ax_products.set_ylim(-prod_max * 1.5, prod_max * 1.5)
        for bar, val in zip(self.bar_prod, products):
            bar.set_height(val)
            bar.set_color(RED if val < 0 else PURPLE)

        # Update output line
        ns = list(range(len(self.out_values)))
        self.line_out.set_data(ns, self.out_values)

        self.frame_text.set_text(f"n = {n}  |  y[n] = {y_n:.4f}")

    def run(self):
        fig = self._build_figure()
        interval = max(20, int(100 / self.speed))
        self.anim = FuncAnimation(fig, self._animate, frames=self.N,
                                   interval=interval, blit=False, repeat=True)
        plt.show()
        return self.anim

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False


class SignalFlowAnimation:
    """
    Animates signal flowing through the DSP chain:
    Source → Noise → FIR Filter → Frequency Analysis → Output
    """

    def __init__(self, t: np.ndarray, original: np.ndarray,
                 noisy: np.ndarray, filtered: np.ndarray):
        self.t = t
        self.original = original
        self.noisy = noisy
        self.filtered = filtered
        self._paused = False

    def run(self):
        fig, axes = plt.subplots(4, 1, figsize=(12, 9))
        fig.patch.set_facecolor(DARK_BG)
        fig.suptitle("Real-Time Signal Flow Animation",
                     color=TEXT_CLR, fontsize=13, fontweight='bold')

        titles = ["① Source Signal", "② After Noise Addition",
                  "③ After FIR Filtering", "④ Difference (Noise Removed)"]
        signals = [self.original, self.noisy, self.filtered,
                   self.noisy - self.filtered]
        colors = [ACCENT, ORANGE, GREEN, RED]
        lines = []

        for ax, title, sig, clr in zip(axes, titles, signals, colors):
            ax.set_facecolor(PANEL_BG)
            ax.set_title(title, color=TEXT_CLR, fontsize=9, fontweight='bold')
            ax.set_xlim(0, self.t[-1])
            ax.set_ylim(np.min(sig) * 1.2 - 0.01, np.max(sig) * 1.2 + 0.01)
            for sp in ax.spines.values():
                sp.set_edgecolor(GRID_CLR)
            ax.grid(True, color=GRID_CLR, linewidth=0.4, alpha=0.6)
            ax.tick_params(colors=TEXT_CLR, labelsize=7)
            line, = ax.plot([], [], color=clr, linewidth=1.2)
            lines.append(line)

        plt.tight_layout(rect=[0, 0, 1, 0.95])

        chunk = max(1, len(self.t) // 200)  # animate 200 frames

        def update(frame):
            end = min((frame + 1) * chunk, len(self.t))
            sigs = [self.original, self.noisy, self.filtered,
                    self.noisy - self.filtered]
            for line, sig in zip(lines, sigs):
                line.set_data(self.t[:end], sig[:end])

        anim = FuncAnimation(fig, update, frames=200,
                              interval=30, blit=False, repeat=True)
        plt.show()
        return anim
