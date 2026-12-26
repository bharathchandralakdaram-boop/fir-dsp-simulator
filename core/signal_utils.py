"""
core/signal_utils.py
Signal generation and noise utilities for the FIR Filter DSP Project.
KL University Hyderabad – ECE Mini Project
"""

import numpy as np
from scipy import signal as sp_signal


class SignalGenerator:
    """Generates various test signals with optional noise."""

    def __init__(self, fs: float = 1000.0, duration: float = 1.0):
        self.fs = fs
        self.duration = duration
        self.t = np.linspace(0, duration, int(fs * duration), endpoint=False)

    def update(self, fs: float, duration: float):
        self.fs = fs
        self.duration = duration
        self.t = np.linspace(0, duration, int(fs * duration), endpoint=False)

    def sine_wave(self, amplitude: float = 1.0, frequency: float = 50.0) -> np.ndarray:
        return amplitude * np.sin(2 * np.pi * frequency * self.t)

    def cosine_wave(self, amplitude: float = 1.0, frequency: float = 50.0) -> np.ndarray:
        return amplitude * np.cos(2 * np.pi * frequency * self.t)

    def square_wave(self, amplitude: float = 1.0, frequency: float = 50.0) -> np.ndarray:
        return amplitude * sp_signal.square(2 * np.pi * frequency * self.t)

    def triangle_wave(self, amplitude: float = 1.0, frequency: float = 50.0) -> np.ndarray:
        return amplitude * sp_signal.sawtooth(2 * np.pi * frequency * self.t, 0.5)

    def composite_signal(self, components: list) -> np.ndarray:
        """
        components: list of dicts with keys 'type', 'amplitude', 'frequency'
        """
        result = np.zeros(len(self.t))
        for comp in components:
            sig_type = comp.get('type', 'sine').lower()
            amp = comp.get('amplitude', 1.0)
            freq = comp.get('frequency', 50.0)
            if sig_type == 'sine':
                result += self.sine_wave(amp, freq)
            elif sig_type == 'cosine':
                result += self.cosine_wave(amp, freq)
            elif sig_type == 'square':
                result += self.square_wave(amp, freq)
            elif sig_type == 'triangle':
                result += self.triangle_wave(amp, freq)
        return result

    def get_time_axis(self) -> np.ndarray:
        return self.t.copy()


class NoiseGenerator:
    """Generates various types of noise signals."""

    @staticmethod
    def gaussian_noise(signal: np.ndarray, snr_db: float = 20.0) -> np.ndarray:
        """Add Gaussian noise to achieve the target SNR in dB."""
        signal_power = np.mean(signal ** 2)
        snr_linear = 10 ** (snr_db / 10.0)
        noise_power = signal_power / snr_linear
        noise = np.random.normal(0, np.sqrt(noise_power), len(signal))
        return noise

    @staticmethod
    def white_noise(length: int, amplitude: float = 0.1) -> np.ndarray:
        """White noise with uniform spectrum."""
        return amplitude * np.random.uniform(-1, 1, length)

    @staticmethod
    def random_noise(length: int, amplitude: float = 0.1) -> np.ndarray:
        """Random noise (standard normal scaled)."""
        return amplitude * np.random.randn(length)

    @staticmethod
    def add_noise(signal: np.ndarray, noise: np.ndarray) -> np.ndarray:
        return signal + noise


def compute_snr(original: np.ndarray, noisy: np.ndarray) -> float:
    """Compute Signal-to-Noise Ratio in dB."""
    noise = noisy - original
    signal_power = np.mean(original ** 2)
    noise_power = np.mean(noise ** 2)
    if noise_power == 0:
        return float('inf')
    return 10 * np.log10(signal_power / noise_power)


def compute_mse(original: np.ndarray, filtered: np.ndarray) -> float:
    """Mean Squared Error between two signals."""
    return float(np.mean((original - filtered) ** 2))


def compute_rmse(original: np.ndarray, filtered: np.ndarray) -> float:
    """Root Mean Squared Error."""
    return float(np.sqrt(compute_mse(original, filtered)))


def compute_noise_reduction(noisy: np.ndarray, filtered: np.ndarray,
                             original: np.ndarray) -> float:
    """Noise reduction percentage after filtering."""
    noise_before = np.mean((noisy - original) ** 2)
    noise_after = np.mean((filtered - original) ** 2)
    if noise_before == 0:
        return 0.0
    return float((1 - noise_after / noise_before) * 100)
