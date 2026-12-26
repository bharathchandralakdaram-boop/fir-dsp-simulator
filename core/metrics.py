"""
core/metrics.py
Performance metrics computation for FIR filter evaluation.
KL University Hyderabad – ECE Mini Project
"""

import numpy as np
import time
from dataclasses import dataclass


@dataclass
class FilterMetrics:
    snr_before: float = 0.0
    snr_after: float = 0.0
    mse: float = 0.0
    rmse: float = 0.0
    noise_reduction_pct: float = 0.0
    passband_ripple_db: float = 0.0
    stopband_atten_db: float = 0.0
    transition_width_hz: float = 0.0
    group_delay_avg: float = 0.0
    execution_time_ms: float = 0.0

    def to_dict(self):
        return {
            "SNR Before (dB)": f"{self.snr_before:.2f}",
            "SNR After (dB)": f"{self.snr_after:.2f}",
            "MSE": f"{self.mse:.6f}",
            "RMSE": f"{self.rmse:.6f}",
            "Noise Reduction (%)": f"{self.noise_reduction_pct:.2f}",
            "Passband Ripple (dB)": f"{self.passband_ripple_db:.4f}",
            "Stopband Attenuation (dB)": f"{self.stopband_atten_db:.2f}",
            "Transition Width (Hz)": f"{self.transition_width_hz:.2f}",
            "Avg Group Delay (samples)": f"{self.group_delay_avg:.2f}",
            "Execution Time (ms)": f"{self.execution_time_ms:.3f}",
        }


def evaluate_filter(original: np.ndarray, noisy: np.ndarray,
                    filtered: np.ndarray, filter_result) -> FilterMetrics:
    """Compute comprehensive metrics for filter performance."""

    def safe_snr(ref, sig):
        noise = sig - ref
        sp = np.mean(ref ** 2)
        np_ = np.mean(noise ** 2)
        if np_ < 1e-12:
            return 99.0
        return float(10 * np.log10(sp / np_))

    snr_before = safe_snr(original, noisy)
    snr_after = safe_snr(original, filtered)

    mse = float(np.mean((original - filtered) ** 2))
    rmse = float(np.sqrt(mse))

    noise_before = np.mean((noisy - original) ** 2)
    noise_after = np.mean((filtered - original) ** 2)
    noise_red = float((1 - noise_after / max(noise_before, 1e-12)) * 100)

    gd_avg = float(np.mean(np.abs(filter_result.group_delay))) \
        if filter_result.group_delay is not None else 0.0

    return FilterMetrics(
        snr_before=snr_before,
        snr_after=snr_after,
        mse=mse,
        rmse=rmse,
        noise_reduction_pct=noise_red,
        passband_ripple_db=filter_result.passband_ripple_db,
        stopband_atten_db=filter_result.stopband_atten_db,
        transition_width_hz=filter_result.transition_width_hz,
        group_delay_avg=gd_avg,
        execution_time_ms=filter_result.design_time_ms,
    )
