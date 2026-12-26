"""Headless regression checks for the simulator's numerical and export code."""
import os
os.environ.setdefault("MPLBACKEND", "Agg")

import tempfile
import unittest
from pathlib import Path

import numpy as np
from scipy.signal import freqz, group_delay

from core.fir_filters import FIRFilterDesigner, FIRFilterSpec, FILTER_TYPES, WINDOW_NAMES
from core.frequency_tools import compute_fft, compute_group_delay, compute_spectrogram
from core.metrics import evaluate_filter
from core.signal_utils import SignalGenerator
from reports.pdf_report import generate_pdf


class DSPTests(unittest.TestCase):
    def setUp(self):
        self.designer = FIRFilterDesigner()

    def test_all_filter_window_pairs(self):
        for ftype in FILTER_TYPES:
            for window in WINDOW_NAMES:
                with self.subTest(filter=ftype, window=window):
                    result = self.designer.design(FIRFilterSpec(filter_type=ftype, window=window))
                    self.assertEqual(len(result.coefficients), 65)
                    np.testing.assert_allclose(result.coefficients, result.coefficients[::-1], atol=1e-12)
                    self.assertTrue(np.isfinite(result.magnitude_db).all())
                    _, h = freqz(result.coefficients, worN=[25, 150, 350], fs=1000)
                    expected = {
                        "lowpass": [True, False, False],
                        "highpass": [False, True, True],
                        "bandpass": [False, True, False],
                        "bandstop": [True, False, True],
                    }[ftype]
                    self.assertTrue(all((abs(v) > 0.9 if good else abs(v) < 0.1)
                                        for v, good in zip(h, expected)))

    def test_order_and_invalid_cutoffs(self):
        self.assertEqual(len(self.designer.design(FIRFilterSpec(order=63)).coefficients), 64)
        for spec in [FIRFilterSpec(filter_type="highpass", order=63),
                     FIRFilterSpec(filter_type="bandstop", order=63),
                     FIRFilterSpec(cutoff=500), FIRFilterSpec(fs=0),
                     FIRFilterSpec(filter_type="bandpass", cutoff=200, cutoff_high=100)]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                self.designer.design(spec)

    def test_fft_dc_nyquist_and_tone(self):
        f, a = compute_fft(np.ones(16), 1000)
        self.assertAlmostEqual(a[0], 1)
        self.assertEqual(f[-1], 500)
        _, a = compute_fft((-1.) ** np.arange(16), 1000)
        self.assertAlmostEqual(a[-1], 1)
        x = SignalGenerator(1000, 1).sine_wave(1.5, 50)
        f, a = compute_fft(x, 1000)
        self.assertEqual(f[np.argmax(a)], 50)
        self.assertAlmostEqual(max(a), 1.5)

    def test_group_delay_frequency_grid(self):
        r = self.designer.design(FIRFilterSpec())
        f, gd = compute_group_delay(r.coefficients, 1000)
        _, expected = group_delay((r.coefficients, [1.0]), w=f, fs=1000)
        np.testing.assert_allclose(gd, expected)
        self.assertAlmostEqual(gd[10], 32)

    def test_small_spectrogram(self):
        f, t, psd = compute_spectrogram(np.array([1., 0., 1.]), 1000)
        self.assertEqual(psd.shape, (len(f), len(t)))
        with self.assertRaises(ValueError):
            compute_spectrogram(np.ones(1), 1000)

    def test_filter_and_pdf(self):
        g = SignalGenerator(1000, 1)
        x = g.sine_wave()
        noisy = x + 0.4 * g.sine_wave(frequency=350)
        r = self.designer.design(FIRFilterSpec())
        y = self.designer.apply_filter(r.coefficients, noisy)
        self.assertEqual(len(y), len(x))
        # Linear-phase FIR latency is 32 samples; compare synchronized signals.
        delay = (len(r.coefficients) - 1) // 2
        self.assertLess(np.mean((x[:-delay] - y[delay:]) ** 2), 0.01)
        m = evaluate_filter(x, noisy, y, r)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.pdf"
            state = dict(t=g.get_time_axis(), fs=1000, original=x, noisy=noisy,
                         filtered=y, filter_result=r)
            generate_pdf(str(path), state, m.to_dict(), self.designer.compare_windows(r.spec))
            self.assertTrue(path.read_bytes().startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()
