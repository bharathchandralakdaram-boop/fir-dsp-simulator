"""Delay-compensated performance metrics for linear-phase FIR filters."""

from dataclasses import dataclass
import numpy as np
from scipy.signal import resample_poly


def format_metric(value, decimals=2, suffix=""):
    """Use explicit notation for undefined and ideal metrics."""
    if np.isnan(value):
        return "N/A"
    if np.isinf(value):
        return ("+" if value > 0 else "-") + "inf" + suffix
    return f"{value:.{decimals}f}{suffix}"


@dataclass
class FilterMetrics:
    snr_before: float
    snr_after: float
    mse: float
    rmse: float
    noise_reduction_pct: float
    passband_ripple_db: float
    stopband_atten_db: float
    transition_width_hz: float
    group_delay_avg: float
    design_time_ms: float
    compared_samples: int

    def to_dict(self):
        return {
            "SNR Before (dB)": format_metric(self.snr_before),
            "SNR After (dB)": format_metric(self.snr_after),
            "MSE": format_metric(self.mse, 6),
            "RMSE": format_metric(self.rmse, 6),
            "Error Power Reduction (%)": format_metric(self.noise_reduction_pct),
            "Passband Ripple (dB)": format_metric(self.passband_ripple_db, 4),
            "Stopband Attenuation (dB)": format_metric(self.stopband_atten_db),
            "Transition Width (Hz)": format_metric(self.transition_width_hz),
            "Nominal Group Delay (samples)": format_metric(self.group_delay_avg),
            "Coefficient Design Time (ms)": format_metric(self.design_time_ms, 3),
            "Compared Samples": str(self.compared_samples),
        }


def ensure_sampling_rate(filter_result, fs):
    if not np.isclose(filter_result.spec.fs, fs, rtol=1e-9, atol=0):
        raise ValueError("Signal and filter sampling frequencies must match.")


def aligned_signals(original, noisy, filtered, coefficients):
    """Use the same reference samples before and after, excluding startup.

    For odd filter order, interpolate half-sample output using 2x polyphase
    resampling; discard 10 samples at both interpolation boundaries.
    """
    original, noisy, filtered = (np.asarray(x, dtype=float) for x in
                                 (original, noisy, filtered))
    if any(x.ndim != 1 or not np.all(np.isfinite(x)) for x in
           (original, noisy, filtered)):
        raise ValueError("Signals must be finite one-dimensional arrays.")
    if not (len(original) == len(noisy) == len(filtered)):
        raise ValueError("Signal lengths must match.")
    order = len(coefficients) - 1
    if order < 0:
        raise ValueError("At least one coefficient is required.")
    delay = order / 2
    edge = 10 if order % 2 else 0
    start = int(np.ceil(order + edge - delay))
    end = min(len(original), int(np.floor(len(filtered) - 1 - edge - delay)) + 1)
    if end <= start:
        return original[:0], noisy[:0], filtered[:0]
    if order % 2:
        upsampled = resample_poly(filtered, 2, 1)
        output = upsampled[2 * np.arange(start, end) + order]
    else:
        output = filtered[start + order // 2:end + order // 2]
    return original[start:end], noisy[start:end], output


def _snr(signal_power, error_power):
    if signal_power == 0:
        return float("nan") if error_power == 0 else -float("inf")
    if error_power == 0:
        return float("inf")
    return float(10 * (np.log10(signal_power) - np.log10(error_power)))


def evaluate_filter(original, noisy, filtered, filter_result):
    reference, before, after = aligned_signals(
        original, noisy, filtered, filter_result.coefficients)
    snr_before = snr_after = mse = rmse = reduction = float("nan")
    if len(reference):
        power = np.mean(reference ** 2)
        error_before = np.mean((before - reference) ** 2)
        mse = float(np.mean((after - reference) ** 2))
        rmse = float(np.sqrt(mse))
        snr_before = _snr(power, error_before)
        snr_after = _snr(power, mse)
        if error_before > 0:
            reduction = float(100 * (1 - mse / error_before))
    return FilterMetrics(
        snr_before, snr_after, mse, rmse, reduction,
        filter_result.passband_ripple_db, filter_result.stopband_atten_db,
        filter_result.transition_width_hz, (len(filter_result.coefficients) - 1) / 2,
        filter_result.design_time_ms, len(reference))
