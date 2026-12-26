"""
core/plotting.py
Centralized matplotlib figure builders for all DSP plots.
KL University Hyderabad – ECE Mini Project
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.figure import Figure
from core.metrics import format_metric

# ── Shared dark style parameters ───────────────────────────────────────────────
DARK_BG   = "#0d1117"
PANEL_BG  = "#161b22"
GRID_CLR  = "#30363d"
TEXT_CLR  = "#e6edf3"
ACCENT    = "#58a6ff"
GREEN     = "#3fb950"
ORANGE    = "#d29922"
RED       = "#f85149"
PURPLE    = "#bc8cff"
TEAL      = "#39d353"


def _apply_dark(fig: Figure, axes):
    fig.patch.set_facecolor(DARK_BG)
    if not hasattr(axes, '__iter__'):
        axes = [axes]
    for ax in axes:
        ax.set_facecolor(PANEL_BG)
        ax.tick_params(colors=TEXT_CLR, labelsize=8)
        ax.xaxis.label.set_color(TEXT_CLR)
        ax.yaxis.label.set_color(TEXT_CLR)
        ax.title.set_color(TEXT_CLR)
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID_CLR)
        ax.grid(True, color=GRID_CLR, linewidth=0.5, alpha=0.7)


def make_signal_figure(t: np.ndarray, original: np.ndarray,
                       noisy: np.ndarray = None,
                       filtered: np.ndarray = None,
                       fs: float = 1000.0) -> Figure:
    rows = 1 + (noisy is not None) + (filtered is not None)
    fig, axes = plt.subplots(rows, 1, figsize=(10, 2.5 * rows), dpi=100)
    if rows == 1:
        axes = [axes]

    idx = 0
    axes[idx].plot(t, original, color=ACCENT, linewidth=1.2)
    axes[idx].set_title("Original Signal", fontsize=10, fontweight='bold')
    axes[idx].set_xlabel("Time (s)")
    axes[idx].set_ylabel("Amplitude")
    idx += 1

    if noisy is not None:
        axes[idx].plot(t, noisy, color=ORANGE, linewidth=0.8, alpha=0.85)
        axes[idx].set_title("Noisy Signal", fontsize=10, fontweight='bold')
        axes[idx].set_xlabel("Time (s)")
        axes[idx].set_ylabel("Amplitude")
        idx += 1

    if filtered is not None:
        axes[idx].plot(t, filtered, color=GREEN, linewidth=1.2)
        axes[idx].set_title("Filtered Signal", fontsize=10, fontweight='bold')
        axes[idx].set_xlabel("Time (s)")
        axes[idx].set_ylabel("Amplitude")

    _apply_dark(fig, axes)
    fig.tight_layout(pad=1.5)
    return fig


def make_frequency_response_figure(w: np.ndarray, magnitude_db: np.ndarray,
                                    phase_deg: np.ndarray,
                                    group_delay: np.ndarray,
                                    title: str = "FIR Filter Frequency Response") -> Figure:
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), dpi=100)

    axes[0].plot(w, magnitude_db, color=ACCENT, linewidth=1.5)
    axes[0].set_title(f"{title} – Magnitude", fontsize=10, fontweight='bold')
    axes[0].set_ylabel("Magnitude (dB)")
    axes[0].set_xlabel("Frequency (Hz)")
    axes[0].axhline(-3, color=RED, linestyle='--', linewidth=0.8, label="-3 dB")
    axes[0].axhline(-30, color=ORANGE, linestyle='--', linewidth=0.8, label="-30 dB")
    axes[0].legend(fontsize=8, facecolor=PANEL_BG, labelcolor=TEXT_CLR)
    axes[0].set_ylim(-100, 5)

    axes[1].plot(w, phase_deg, color=PURPLE, linewidth=1.2)
    axes[1].set_title("Phase Response", fontsize=10, fontweight='bold')
    axes[1].set_ylabel("Phase (degrees)")
    axes[1].set_xlabel("Frequency (Hz)")

    gd_clipped = np.clip(group_delay, -500, 500)
    axes[2].plot(w, gd_clipped, color=GREEN, linewidth=1.2)
    axes[2].set_title("Group Delay", fontsize=10, fontweight='bold')
    axes[2].set_ylabel("Group Delay (samples)")
    axes[2].set_xlabel("Frequency (Hz)")

    _apply_dark(fig, axes)
    fig.tight_layout(pad=1.5)
    return fig


def make_impulse_step_figure(impulse: np.ndarray,
                              step: np.ndarray) -> Figure:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), dpi=100)

    n = np.arange(len(impulse))
    axes[0].stem(n, impulse, linefmt='C0-',
                 markerfmt='C0o', basefmt='grey')
    axes[0].set_title("Impulse Response", fontsize=10, fontweight='bold')
    axes[0].set_xlabel("Sample (n)")
    axes[0].set_ylabel("h[n]")

    axes[1].plot(n, step, color=GREEN, linewidth=1.3)
    axes[1].set_title("Step Response", fontsize=10, fontweight='bold')
    axes[1].set_xlabel("Sample (n)")
    axes[1].set_ylabel("y[n]")

    _apply_dark(fig, axes)
    fig.tight_layout(pad=1.5)
    return fig


def make_fft_figure(freqs: np.ndarray, magnitude: np.ndarray,
                    label: str = "FFT Spectrum") -> Figure:
    fig, ax = plt.subplots(figsize=(10, 4), dpi=100)
    ax.plot(freqs, magnitude, color=ACCENT, linewidth=1.2)
    ax.set_title(label, fontsize=11, fontweight='bold')
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude")
    ax.fill_between(freqs, 0, magnitude, alpha=0.2, color=ACCENT)
    _apply_dark(fig, [ax])
    fig.tight_layout()
    return fig


def make_window_comparison_figure(windows_data: dict) -> Figure:
    """
    windows_data: dict mapping window_name -> FIRFilterResult
    """
    colors = [ACCENT, GREEN, ORANGE, PURPLE]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), dpi=100)

    for i, (name, result) in enumerate(windows_data.items()):
        clr = colors[i % len(colors)]
        axes[0].plot(result.w, result.magnitude_db,
                     label=name.capitalize(), color=clr, linewidth=1.4)

    axes[0].set_title("Magnitude Response Comparison", fontsize=11, fontweight='bold')
    axes[0].set_xlabel("Frequency (Hz)")
    axes[0].set_ylabel("Magnitude (dB)")
    axes[0].set_ylim(-110, 5)
    axes[0].axhline(-40, color=RED, linestyle='--', linewidth=0.7, alpha=0.6)
    axes[0].legend(fontsize=9, facecolor=PANEL_BG, labelcolor=TEXT_CLR)

    # Bar chart of stopband attenuation
    names = [n.capitalize() for n in windows_data.keys()]
    attens = [r.stopband_atten_db for r in windows_data.values()]
    bar_colors = colors[:len(names)]
    bars = axes[1].bar(names, [a if np.isfinite(a) else 0 for a in attens], color=bar_colors, alpha=0.85, width=0.5)
    axes[1].set_title("Stopband Attenuation by Window", fontsize=11, fontweight='bold')
    axes[1].set_xlabel("Window Type")
    axes[1].set_ylabel("Attenuation (dB)")
    for bar, val in zip(bars, attens):
        axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                     format_metric(val, 1, " dB"), ha='center', va='bottom',
                     color=TEXT_CLR, fontsize=8)

    _apply_dark(fig, axes)
    fig.tight_layout(pad=1.5)
    return fig


def make_pole_zero_figure(zeros: np.ndarray) -> Figure:
    """Display zeros on the Z-plane (FIR has no poles except at origin)."""
    fig, ax = plt.subplots(figsize=(5, 5), dpi=100)

    # Unit circle
    theta = np.linspace(0, 2 * np.pi, 300)
    ax.plot(np.cos(theta), np.sin(theta), color=GRID_CLR, linewidth=1.2, zorder=1)
    ax.axhline(0, color=GRID_CLR, linewidth=0.6)
    ax.axvline(0, color=GRID_CLR, linewidth=0.6)

    # Plot zeros
    ax.scatter(zeros.real, zeros.imag, marker='o', s=30,
               facecolors='none', edgecolors=ACCENT, linewidths=1.2, label='Zeros', zorder=3)

    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect('equal')
    ax.set_title("Z-Plane (Zeros)", fontsize=11, fontweight='bold')
    ax.set_xlabel("Real")
    ax.set_ylabel("Imaginary")
    ax.legend(fontsize=9, facecolor=PANEL_BG, labelcolor=TEXT_CLR)

    _apply_dark(fig, [ax])
    fig.tight_layout()
    return fig


def make_overlay_comparison_figure(t: np.ndarray, original: np.ndarray,
                                    noisy: np.ndarray, filtered: np.ndarray) -> Figure:
    fig, ax = plt.subplots(figsize=(12, 5), dpi=100)
    ax.plot(t, noisy, color=ORANGE, linewidth=0.7, alpha=0.7, label="Noisy")
    ax.plot(t, original, color=TEAL, linewidth=1.0, alpha=0.6, label="Original")
    ax.plot(t, filtered, color=ACCENT, linewidth=1.4, label="Filtered (causal)")
    ax.set_title("Before vs After Filtering", fontsize=12, fontweight='bold')
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Amplitude")
    ax.legend(fontsize=10, facecolor=PANEL_BG, labelcolor=TEXT_CLR)
    _apply_dark(fig, [ax])
    fig.tight_layout()
    return fig
