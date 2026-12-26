"""Regression tests for delay compensation, measured response and animation data."""
import os
os.environ.setdefault("MPLBACKEND", "Agg")

import unittest
import numpy as np
from scipy.signal import lfilter
from matplotlib.backends.backend_agg import FigureCanvasAgg

from core.fir_filters import FIRFilterDesigner, FIRFilterSpec, FILTER_TYPES
from core.metrics import aligned_signals, evaluate_filter, ensure_sampling_rate
from core.signal_utils import SignalGenerator, NoiseGenerator
from core.animations import FIRTapAnimation, SignalFlowAnimation


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.designer = FIRFilterDesigner()
        self.g = SignalGenerator(1000, 1)
        self.x = self.g.sine_wave()
        self.noisy = self.x + 0.4 * self.g.sine_wave(frequency=350)

    def test_integer_and_half_sample_alignment(self):
        for order in [64, 63]:
            with self.subTest(order=order):
                fr = self.designer.design(FIRFilterSpec(order=order))
                y = self.designer.apply_filter(fr.coefficients, self.noisy)
                m = evaluate_filter(self.x, self.noisy, y, fr)
                self.assertGreater(m.compared_samples, 800)
                self.assertLess(m.mse, 1e-4)
                self.assertGreater(m.snr_after - m.snr_before, 30)
                self.assertAlmostEqual(m.group_delay_avg, order / 2)
                self.assertGreater(m.noise_reduction_pct, 99.9)

    def test_delay_only_and_short_signal(self):
        x = np.arange(10, dtype=float)
        y = lfilter([0, 1, 0], [1], x)
        ref, before, out = aligned_signals(x, x, y, [0, 1, 0])
        np.testing.assert_array_equal(ref, out)
        self.assertEqual(len(ref), 8)
        fr = self.designer.design(FIRFilterSpec())
        m = evaluate_filter(x, x, x, fr)
        self.assertEqual(m.compared_samples, 0)
        self.assertEqual(m.to_dict()["MSE"], "N/A")

    def test_no_noise_and_silence(self):
        fr = self.designer.design(FIRFilterSpec())
        y = self.designer.apply_filter(fr.coefficients, self.x)
        m = evaluate_filter(self.x, self.x, y, fr)
        self.assertTrue(np.isposinf(m.snr_before))
        self.assertTrue(np.isnan(m.noise_reduction_pct))
        self.assertEqual(m.to_dict()["Error Power Reduction (%)"], "N/A")
        zero = np.zeros(1000)
        silent = evaluate_filter(zero, zero, zero, fr)
        self.assertTrue(np.isnan(silent.snr_before))

    def test_transition_measured_for_all_filter_types(self):
        for ftype in FILTER_TYPES:
            r = self.designer.design(FIRFilterSpec(filter_type=ftype))
            self.assertTrue(10 < r.transition_width_hz < 50)
        hamming = self.designer.design(FIRFilterSpec(window="hamming"))
        blackman = self.designer.design(FIRFilterSpec(window="blackman"))
        self.assertGreater(blackman.transition_width_hz, hamming.transition_width_hz)
        low = self.designer.design(FIRFilterSpec(order=2))
        self.assertTrue(np.isnan(low.transition_width_hz))

    def test_signal_validation_and_time_axis(self):
        g = SignalGenerator(13, .9)
        np.testing.assert_allclose(np.diff(g.get_time_axis()), 1/13)
        for fs, duration in [(0, 1), (1000, 0), (1000, np.nan), (1e9, 1)]:
            with self.assertRaises(ValueError):
                SignalGenerator(fs, duration)
        for tone in [-1, 500, float("nan")]:
            with self.assertRaises(ValueError):
                self.g.sine_wave(frequency=tone)
        with self.assertRaises(ValueError):
            NoiseGenerator.gaussian_noise(self.x, float("inf"))
        with self.assertRaises(ValueError):
            NoiseGenerator.white_noise(10, -1)

    def test_sampling_rate_guard(self):
        fr = self.designer.design(FIRFilterSpec())
        ensure_sampling_rate(fr, 1000)
        with self.assertRaises(ValueError):
            ensure_sampling_rate(fr, 2000)

    def test_animation_all_taps_and_repeat(self):
        fr = self.designer.design(FIRFilterSpec())
        anim = FIRTapAnimation(fr.coefficients, self.noisy[:200])
        actual = lfilter(fr.coefficients, [1], self.noisy[:200])
        for i in range(200):
            delay, products, value = anim.frame_data(i)
            self.assertEqual(len(products), 65)
            self.assertAlmostEqual(value, actual[i], places=12)
        fig = anim._build_figure()
        canvas = FigureCanvasAgg(fig)
        anim._animate(199)
        self.assertEqual(len(anim.line_out.get_ydata()), 200)
        anim._animate(0)
        self.assertEqual(len(anim.line_out.get_ydata()), 1)
        canvas.draw()

    def test_flow_animation_final_frame(self):
        t = self.g.get_time_axis()[:257]
        anim = SignalFlowAnimation(t, self.x[:257], self.noisy[:257], self.x[:257])
        fig = anim._build_figure()
        canvas = FigureCanvasAgg(fig)
        anim._animate(anim.frames - 1)
        self.assertEqual(len(anim.lines[0].get_xdata()), 257)
        anim._animate(0)
        self.assertLess(len(anim.lines[0].get_xdata()), 257)
        canvas.draw()


if __name__ == "__main__":
    unittest.main()
