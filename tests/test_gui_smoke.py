"""Optional Tk smoke test; skipped when a graphical session is unavailable."""
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch


class DesktopSmokeTest(unittest.TestCase):
    def test_basic_desktop_workflow(self):
        try:
            import tkinter as tk
            import ttkbootstrap  # noqa
        except ImportError as exc:
            self.skipTest(str(exc))
        try:
            probe = tk.Tk()
            probe.withdraw()
            probe.destroy()
        except tk.TclError as exc:
            self.skipTest(f"Graphical session unavailable: {exc}")
        from main import FIRDSPApp
        from core.animations import FIRTapAnimation, SignalFlowAnimation

        app = FIRDSPApp()
        self.addCleanup(app._on_close)
        p = app._pages
        with patch("tkinter.messagebox.showerror", side_effect=AssertionError("GUI error")), \
             patch("tkinter.messagebox.showwarning", side_effect=AssertionError("Unexpected GUI warning")), \
             patch("tkinter.messagebox.showinfo"):
            app._navigate("signal")
            p["signal"]._generate()
            p["signal"]._save_state()
            app._navigate("fir")
            p["fir"]._design()
            p["fir"]._save()
            app._navigate("simulation")
            p["simulation"]._run_filter()
            self.assertIsNotNone(app.app_state["filtered"])
            app._navigate("frequency")
            p["frequency"]._plot_all()
            p["frequency"]._plot_group_delay()
            app._navigate("window")
            p["window"]._compare()
            app._navigate("dashboard")
            p["dashboard"]._refresh()
            p["dashboard"]._benchmark()
            state = app.app_state
            tap = FIRTapAnimation(state["filter_result"].coefficients, state["noisy"][:100]).run(app.root)
            flow = SignalFlowAnimation(state["t"], state["original"], state["noisy"], state["filtered"]).run(app.root)
            app.root.update()
            tap.destroy()
            flow.destroy()
            app._navigate("report")
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "report.pdf"
                p["report"]._pdf_path_var.set(str(path))
                p["report"]._export_pdf()
                self.assertTrue(path.read_bytes().startswith(b"%PDF-"))
                with patch("tkinter.filedialog.askdirectory", return_value=temp):
                    p["report"]._export_all_png()
                self.assertTrue((Path(temp) / "freq_response.png").exists())
                with patch("tkinter.filedialog.asksaveasfilename", return_value=str(Path(temp) / "metrics.csv")):
                    p["report"]._export_metrics_csv()
                self.assertTrue((Path(temp) / "metrics.csv").exists())
