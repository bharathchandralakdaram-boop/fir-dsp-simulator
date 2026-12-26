"""FIR and signal-flow animations; figures can be rendered headlessly."""

import numpy as np
from scipy.signal import lfilter
from matplotlib.figure import Figure
from matplotlib.animation import FuncAnimation

DARK_BG = "#0d1117"
PANEL_BG = "#161b22"
TEXT_CLR = "#e6edf3"
COLORS = ["#58a6ff", "#d29922", "#3fb950", "#f85149"]


def _style(fig, axes):
    fig.patch.set_facecolor(DARK_BG)
    for ax in axes:
        ax.set_facecolor(PANEL_BG)
        ax.tick_params(colors=TEXT_CLR, labelsize=8)
        ax.title.set_color(TEXT_CLR)
        ax.xaxis.label.set_color(TEXT_CLR)
        ax.yaxis.label.set_color(TEXT_CLR)
        ax.grid(alpha=0.25)


def _show(parent, fig, callback, frames, interval, title):
    """Create the Tk window and timer on the caller's main GUI thread."""
    import tkinter as tk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    window = tk.Toplevel(parent)
    window.title(title)
    window.geometry("1000x720")
    canvas = FigureCanvasTkAgg(fig, master=window)
    canvas.get_tk_widget().pack(fill="both", expand=True)
    anim = FuncAnimation(fig, callback, frames=frames, interval=interval,
                         repeat=True, cache_frame_data=False)
    window.animation = anim  # keep timer alive
    paused = False

    def toggle():
        nonlocal paused
        paused = not paused
        if paused:
            anim.pause()
        else:
            anim.resume()
        button.configure(text="Resume" if paused else "Pause")

    def close():
        if anim.event_source is not None:
            anim.event_source.stop()
        window.destroy()

    button = tk.Button(window, text="Pause", command=toggle)
    button.pack(pady=4)
    window.protocol("WM_DELETE_WINDOW", close)
    # Stop child-window timers when the root is closed too.
    def on_destroy(event):
        if event.widget is window and anim.event_source is not None:
            anim.event_source.stop()
    window.bind("<Destroy>", on_destroy, add="+")
    canvas.draw()
    return window


class FIRTapAnimation:
    """Full-tap convolution with a compact delay-line visualization."""

    def __init__(self, coefficients, input_signal, speed=1.0):
        self.h = np.asarray(coefficients, dtype=float)
        self.x = np.asarray(input_signal, dtype=float)
        if self.h.ndim != 1 or self.x.ndim != 1 or not len(self.h) or not len(self.x):
            raise ValueError("Animation needs non-empty coefficients and signal.")
        if not np.isfinite(speed) or speed <= 0:
            raise ValueError("Animation speed must be positive.")
        self.speed = speed
        self.M = len(self.h)
        self.N = len(self.x)
        self.shown = min(16, self.M)
        self.output = lfilter(self.h, [1.0], self.x)

    def frame_data(self, n):
        idx = n - np.arange(self.M)
        delay = np.zeros(self.M)
        valid = (idx >= 0) & (idx < self.N)
        delay[valid] = self.x[idx[valid]]
        products = delay * self.h
        return delay, products, float(products.sum())

    def _build_figure(self):
        self.fig = Figure(figsize=(10, 7), layout="constrained")
        axes = self.fig.subplots(3, 1)
        self.ax_taps, self.ax_products, self.ax_output = axes
        for ax, title in zip(axes, [
            f"Delay line — first {self.shown} of {self.M} taps",
            f"Coefficient × sample — first {self.shown} taps",
            f"Output — sum of all {self.M} tap products",
        ]):
            ax.set_title(title)
        self.bar_taps = self.ax_taps.bar(range(self.shown), np.zeros(self.shown), color=COLORS[0])
        self.bar_prod = self.ax_products.bar(range(self.shown), np.zeros(self.shown), color=COLORS[1])
        self.line_out, = self.ax_output.plot([], [], color=COLORS[2])
        self.ax_output.set_xlim(0, max(1, self.N - 1))
        peak = max(float(np.max(np.abs(self.output))) * 1.15, 0.01)
        self.ax_output.set_ylim(-peak, peak)
        self.frame_text = self.fig.suptitle("FIR convolution")
        self.frame_text.set_color(TEXT_CLR)
        _style(self.fig, axes)
        return self.fig

    def _animate(self, n):
        delay, products, output = self.frame_data(n)
        for bars, values, ax in [(self.bar_taps, delay, self.ax_taps),
                                 (self.bar_prod, products, self.ax_products)]:
            peak = max(float(np.max(np.abs(values[:self.shown]))) * 1.15, 0.001)
            ax.set_ylim(-peak, peak)
            for bar, val in zip(bars, values):
                bar.set_height(val)
        self.line_out.set_data(np.arange(n + 1), self.output[:n + 1])
        self.frame_text.set_text(f"Sample {n} — full convolution y[n] = {output:.5f}")

    def run(self, parent):
        return _show(parent, self._build_figure(), self._animate,
                     self.N, max(20, int(100 / self.speed)), "FIR tap animation")


class SignalFlowAnimation:
    def __init__(self, t, original, noisy, filtered):
        self.t = np.asarray(t)
        original, noisy, filtered = map(np.asarray, (original, noisy, filtered))
        if len(self.t) < 2 or not (len(self.t) == len(original) == len(noisy) == len(filtered)):
            raise ValueError("Signal-flow arrays must contain matching samples.")
        self.signals = [original, noisy, filtered, noisy - filtered]
        self.frames = min(200, len(self.t))

    def _build_figure(self):
        self.fig = Figure(figsize=(10, 8), layout="constrained")
        axes = self.fig.subplots(4, 1)
        self.lines = []
        for ax, title, sig, color in zip(axes, [
            "Source signal", "Noisy signal", "Causal FIR output",
            "Input minus output (includes phase delay)",
        ], self.signals, COLORS):
            ax.set_title(title)
            ax.set_xlim(self.t[0], self.t[-1])
            peak = max(float(np.max(np.abs(sig))) * 1.15, 0.01)
            ax.set_ylim(-peak, peak)
            line, = ax.plot([], [], color=color)
            self.lines.append(line)
        _style(self.fig, axes)
        return self.fig

    def _animate(self, frame):
        end = (len(self.t) * (frame + 1) + self.frames - 1) // self.frames
        for line, sig in zip(self.lines, self.signals):
            line.set_data(self.t[:end], sig[:end])

    def run(self, parent):
        return _show(parent, self._build_figure(), self._animate,
                     self.frames, 30, "Signal-flow animation")
