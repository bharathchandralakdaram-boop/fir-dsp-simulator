"""
core/frequency_tools.py
Frequency analysis utilities: FFT, PSD, spectrogram.
KL University Hyderabad – ECE Mini Project
"""

import numpy as np
from scipy import signal as sp_signal
from scipy.fft import rfft, rfftfreq


def compute_fft(x: np.ndarray, fs: float):
    """Return positive-frequency magnitude spectrum."""
    N = len(x)
    if N == 0 or not np.isfinite(fs) or fs <= 0:
        raise ValueError("FFT requires samples and a positive sampling frequency.")
    freqs = rfftfreq(N, d=1.0 / fs)
    magnitude = np.abs(rfft(x)) / N
    magnitude[1:] *= 2
    if N % 2 == 0:
        magnitude[-1] /= 2
    return freqs, magnitude


def compute_power_spectrum(x: np.ndarray, fs: float):
    """One-sided power spectral density via Welch's method."""
    freqs, psd = sp_signal.welch(x, fs=fs, nperseg=min(256, len(x)))
    return freqs, psd


def compute_spectrogram(x: np.ndarray, fs: float):
    """Short-time Fourier transform spectrogram."""
    if len(x) < 2:
        raise ValueError("Spectrogram requires at least two samples.")
    f, t, Sxx = sp_signal.spectrogram(
        x, fs=fs, nperseg=min(128, max(2, len(x) // 4)))
    return f, t, 10 * np.log10(Sxx + 1e-12)


def compute_group_delay(coefficients: np.ndarray, fs: float, N: int = 512):
    """Compute group delay of FIR filter."""
    freqs = np.linspace(0, fs / 2, N, endpoint=False)
    return sp_signal.group_delay((coefficients, [1.0]), w=freqs, fs=fs)
