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
        w, H = sp_signal.freqz(coefficients, worN=8192, fs=spec.fs, include_nyquist=True)
        magnitude = np.abs(H)
        magnitude_db = 20 * np.log10(np.maximum(magnitude, 1e-10))
        phase_deg = np.angle(H, deg=True)

        # Group delay
        # Symmetric FIR has constant delay except at spectral nulls.
        gd = np.full_like(w, (len(coefficients) - 1) / 2)
        gd[magnitude < 1e-8] = np.nan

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
        if not isinstance(spec.order, (int, np.integer)) or not 1 <= spec.order <= 256:
            raise ValueError("Filter order must be an integer from 1 to 256.")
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

    def _compute_metrics(self, spec, w, mag_db):
        """Measure local -3/-30 dB crossings and fixed-margin band metrics.

        The transition width for a two-edge filter is the widest edge.
        A missing crossing or empty mask produces NaN rather than false zero.
        """
        nyq = spec.fs / 2
        edges = [spec.cutoff]
        if spec.filter_type in ("bandpass", "bandstop"):
            edges.append(spec.cutoff_high)
        pass_left = spec.filter_type in ("lowpass", "bandstop")
        bounds = [0.0] + [(a + b) / 2 for a, b in zip(edges, edges[1:])] + [nyq]
        widths = []
        # A common mask margin per edge, independent of the selected window.
        pb = np.zeros(len(w), dtype=bool)
        sb = np.zeros(len(w), dtype=bool)
        for i, (lo, hi) in enumerate(zip([0.0] + edges, edges + [nyq])):
            left_margin = 0 if i == 0 else 0.15 * min(lo - ([0.0] + edges)[i-1], hi - lo)
            right_margin = 0 if i == len(edges) else 0.15 * min(hi - lo, (edges + [nyq])[i+1] - hi)
            mask = (w >= lo + left_margin) & (w <= hi - right_margin)
            if pass_left == (i % 2 == 0):
                pb |= mask
            else:
                sb |= mask

        def crossing(freq, response, level, edge):
            indices = np.flatnonzero((response[:-1] >= level) & (response[1:] < level))
            if not len(indices):
                return np.nan
            candidates = [freq[j] + (level - response[j]) /
                          (response[j+1] - response[j]) * (freq[j+1] - freq[j])
                          for j in indices]
            return min(candidates, key=lambda x: abs(x - edge))

        for i, edge in enumerate(edges):
            mask = (w >= bounds[i]) & (w <= bounds[i+1])
            freq, response = w[mask], mag_db[mask]
            descending = pass_left == (i % 2 == 0)
            if not descending:
                freq, response = freq[::-1], response[::-1]
            p = crossing(freq, response, -3, edge)
            q = crossing(freq, response, -30, edge)
            width = (q - p) if descending else (p - q)
            widths.append(width if np.isfinite(width) and width >= 0 else np.nan)
        return (
            float(np.ptp(mag_db[pb])) if pb.any() else np.nan,
            float(-np.max(mag_db[sb])) if sb.any() else np.nan,
            float(max(widths)) if np.all(np.isfinite(widths)) else np.nan,
        )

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
