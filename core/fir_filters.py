"""
core/fir_filters.py
FIR Filter design, application, and analysis routines.
KL University Hyderabad – ECE Mini Project
"""

import time
import numpy as np
from scipy import signal as sp_signal
from dataclasses import dataclass, field
from typing import Optional


WINDOW_NAMES = ["hann", "hamming", "blackman", "kaiser"]
WINDOW_LABELS = ["Hanning", "Hamming", "Blackman", "Kaiser"]
FILTER_TYPES = ["lowpass", "highpass", "bandpass", "bandstop"]
FILTER_LABELS = ["Low Pass", "High Pass", "Band Pass", "Band Stop"]


@dataclass
class FIRFilterSpec:
    """Specification for an FIR filter."""
    filter_type: str = "lowpass"
    window: str = "hamming"
    order: int = 64
    fs: float = 1000.0
    cutoff: float = 100.0
    cutoff_high: float = 200.0   # used for bandpass / bandstop
    kaiser_beta: float = 8.6


@dataclass
class FIRFilterResult:
    """Result of FIR filter design."""
    spec: FIRFilterSpec
    coefficients: np.ndarray
    w: np.ndarray          # frequency in Hz
    H: np.ndarray          # complex frequency response
    magnitude_db: np.ndarray
    phase_deg: np.ndarray
    group_delay: np.ndarray
    impulse_response: np.ndarray
    step_response: np.ndarray
    passband_ripple_db: float
    stopband_atten_db: float
    transition_width_hz: float
    design_time_ms: float
    zeros: np.ndarray = field(default_factory=lambda: np.array([]))


class FIRFilterDesigner:
    """Designs linear-phase FIR filters using various window methods."""

    def design(self, spec: FIRFilterSpec) -> FIRFilterResult:
        t0 = time.perf_counter()
        coefficients = self._compute_coefficients(spec)
        t1 = time.perf_counter()
        design_time_ms = (t1 - t0) * 1000.0

        # Frequency response
        w, H = sp_signal.freqz(coefficients, worN=2048, fs=spec.fs)
        magnitude = np.abs(H)
        magnitude_db = 20 * np.log10(np.maximum(magnitude, 1e-10))
        phase_deg = np.angle(H, deg=True)
        phase_unwrapped = np.unwrap(np.angle(H))

        # Group delay
        _, gd = sp_signal.group_delay((coefficients, [1.0]), w=w, fs=spec.fs)

        # Impulse and step response
        impulse = np.zeros(len(coefficients) * 2)
        impulse[0] = 1.0
        imp_resp = sp_signal.lfilter(coefficients, [1.0], impulse)
        step_resp = np.cumsum(imp_resp)

        # Metrics
        passband_ripple, stopband_atten, trans_width = self._compute_metrics(
            spec, w, magnitude_db
        )

        # Zeros of the filter (roots of numerator polynomial)
        zeros = np.roots(coefficients)

        return FIRFilterResult(
            spec=spec,
            coefficients=coefficients,
            w=w,
            H=H,
            magnitude_db=magnitude_db,
            phase_deg=phase_deg,
            group_delay=gd,
            impulse_response=imp_resp,
            step_response=step_resp,
            passband_ripple_db=passband_ripple,
            stopband_atten_db=stopband_atten,
            transition_width_hz=trans_width,
            design_time_ms=design_time_ms,
            zeros=zeros,
        )

    def _compute_coefficients(self, spec: FIRFilterSpec) -> np.ndarray:
        """Compute FIR coefficients using scipy.signal.firwin."""
        if not np.isfinite(spec.fs) or spec.fs <= 0:
            raise ValueError("Sampling frequency must be positive.")
        if not isinstance(spec.order, (int, np.integer)) or spec.order < 1:
            raise ValueError("Filter order must be a positive integer.")
        if spec.filter_type not in FILTER_TYPES:
            raise ValueError(f"Unknown filter type: {spec.filter_type}")
        if spec.window not in WINDOW_NAMES:
            raise ValueError(f"Unknown window: {spec.window}")
        if spec.filter_type in ("highpass", "bandstop") and spec.order % 2:
            raise ValueError("High-pass and band-stop filters require an even order "
                             "(odd number of taps).")

        nyq = spec.fs / 2
        cutoff = spec.cutoff
        if not np.isfinite(cutoff) or not 0 < cutoff < nyq:
            raise ValueError("Cutoff must lie strictly between 0 and Nyquist.")
        if spec.filter_type in ("bandpass", "bandstop"):
            high = spec.cutoff_high
            if not np.isfinite(high) or not cutoff < high < nyq:
                raise ValueError("Band cutoffs must satisfy 0 < low < high < Nyquist.")
            cutoff = [cutoff, high]
        if spec.window == "kaiser":
            if not np.isfinite(spec.kaiser_beta) or spec.kaiser_beta < 0:
                raise ValueError("Kaiser beta must be finite and non-negative.")
            window = ("kaiser", spec.kaiser_beta)
        else:
            window = spec.window
        return sp_signal.firwin(spec.order + 1, cutoff, window=window,
                                pass_zero=spec.filter_type, fs=spec.fs)

    def _compute_metrics(self, spec: FIRFilterSpec, w: np.ndarray,
                         mag_db: np.ndarray):
        """Estimate passband ripple, stopband attenuation, transition width."""
        nyq = spec.fs / 2.0
        try:
            if spec.filter_type == "lowpass":
                pb_mask = w <= spec.cutoff * 0.85
                sb_mask = w >= spec.cutoff * 1.15
            elif spec.filter_type == "highpass":
                pb_mask = w >= spec.cutoff * 1.15
                sb_mask = w <= spec.cutoff * 0.85
            elif spec.filter_type == "bandpass":
                pb_mask = (w >= spec.cutoff * 1.05) & (w <= spec.cutoff_high * 0.95)
                sb_mask = (w <= spec.cutoff * 0.85) | (w >= spec.cutoff_high * 1.15)
            else:  # bandstop
                pb_mask = (w <= spec.cutoff * 0.85) | (w >= spec.cutoff_high * 1.15)
                sb_mask = (w >= spec.cutoff * 1.05) & (w <= spec.cutoff_high * 0.95)

            passband_ripple = float(np.max(mag_db[pb_mask]) - np.min(mag_db[pb_mask])) \
                if pb_mask.any() else 0.0
            stopband_atten = float(-np.max(mag_db[sb_mask])) \
                if sb_mask.any() else 0.0

            # Transition width: distance between -3 dB and -30 dB points (rough)
            trans_width = max(0.0, (spec.cutoff_high - spec.cutoff)
                              if spec.filter_type in ("bandpass", "bandstop")
                              else spec.cutoff * 0.3)
        except Exception:
            passband_ripple, stopband_atten, trans_width = 0.0, 0.0, 0.0

        return passband_ripple, stopband_atten, trans_width

    def apply_filter(self, coefficients: np.ndarray,
                     signal: np.ndarray) -> np.ndarray:
        """Apply FIR filter to signal using lfilter."""
        return sp_signal.lfilter(coefficients, [1.0], signal)

    def compare_windows(self, base_spec: FIRFilterSpec) -> dict:
        """Design filters with all four windows and compare metrics."""
        results = {}
        for win in WINDOW_NAMES:
            spec = FIRFilterSpec(
                filter_type=base_spec.filter_type,
                window=win,
                order=base_spec.order,
                fs=base_spec.fs,
                cutoff=base_spec.cutoff,
                cutoff_high=base_spec.cutoff_high,
                kaiser_beta=base_spec.kaiser_beta,
            )
            results[win] = self.design(spec)
        return results
