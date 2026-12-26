"""
main.py
Application entry point for the FIR Filter DSP Simulator.
KL University Hyderabad – ECE Department – Section 2

Run:
    python main.py

Authors:
    2510040033 – S. Shreyansh Rao
    2510040077 – T. Ashrith Reddy
    2510040010 – G. Hari Chandra Reddy
    2510040031 – L. Bharath Chandra

Guides:
    Dr. Jitendra Sharma
    Dr. Vivek Pathak
"""

import sys
import os
import tkinter as tk
import matplotlib
# Figures are embedded explicitly with FigureCanvasTkAgg.
matplotlib.use("Agg")
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# ── Ensure project root is on the path ────────────────────────────────────────
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from gui.style import (
    C_BG, C_SIDEBAR, C_CARD, C_BORDER, C_TEXT, C_TEXT_DIM,
    C_ACCENT, C_GREEN, C_ORANGE, C_RED, C_PURPLE,
    FONT_TITLE, FONT_HEAD, FONT_SUB, FONT_BODY, FONT_SMALL, FONT_MONO,
    MENU_ITEMS, separator,
)


# ── Splash screen ──────────────────────────────────────────────────────────────
class SplashScreen(tk.Toplevel):
    """Animated loading splash displayed before the main window opens."""

    def __init__(self, master):
        super().__init__(master)
        self.overrideredirect(True)
        self.configure(bg="#010409")

        sw = master.winfo_screenwidth()
        sh = master.winfo_screenheight()
        w, h = 540, 300
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

        tk.Label(self,
                 text="KL University Hyderabad",
                 font=("Segoe UI", 11), fg=C_TEXT_DIM,
                 bg="#010409").pack(pady=(30, 0))
        tk.Label(self,
                 text="FIR Filter DSP Simulator",
                 font=("Segoe UI", 20, "bold"), fg=C_ACCENT,
                 bg="#010409").pack(pady=(6, 0))
        tk.Label(self,
                 text="Design & Analysis of Linear Phase FIR Filters",
                 font=("Segoe UI", 10), fg=C_TEXT,
                 bg="#010409").pack(pady=(4, 0))

        separator_line = tk.Frame(self, bg=C_ACCENT, height=1)
        separator_line.pack(fill="x", padx=40, pady=16)

        self._prog_var = tk.DoubleVar(value=0)
        self._prog = ttk.Progressbar(self, variable=self._prog_var,
                                      maximum=100, length=420,
                                      bootstyle="info striped")
        self._prog.pack(pady=4)

        self._msg = tk.Label(self, text="Initialising…",
                              font=FONT_SMALL, fg=C_TEXT_DIM, bg="#010409")
        self._msg.pack(pady=8)

        tk.Label(self,
                 text="S. Shreyansh Rao  ·  T. Ashrith Reddy  ·  "
                      "G. Hari Chandra Reddy  ·  L. Bharath Chandra",
                 font=("Segoe UI", 8), fg=C_BORDER,
                 bg="#010409").pack(side="bottom", pady=14)

        self._steps = [
            (15,  "Loading NumPy / SciPy…"),
            (30,  "Loading Matplotlib…"),
            (45,  "Initialising GUI framework…"),
            (60,  "Building Signal Generator…"),
            (72,  "Building FIR Designer…"),
            (82,  "Building Frequency Analyser…"),
            (91,  "Building Dashboard…"),
            (99,  "Finalising…"),
            (100, "Ready!"),
        ]
        self._step_idx = 0
        self.after(120, self._advance)

    def _advance(self):
        if self._step_idx < len(self._steps):
            pct, msg = self._steps[self._step_idx]
            self._prog_var.set(pct)
            self._msg.configure(text=msg)
            self._step_idx += 1
            self.after(160, self._advance)
        else:
            self.after(200, self.destroy)


# ── Sidebar button ─────────────────────────────────────────────────────────────
class SidebarButton(tk.Frame):
    """A single sidebar navigation item with hover effect."""

    def __init__(self, parent, text: str, key: str,
                 on_click, **kw):
        super().__init__(parent, bg=C_SIDEBAR, cursor="hand2", **kw)
        self._key = key
        self._on_click = on_click
        self._active = False

        self._lbl = tk.Label(self, text=text, font=("Segoe UI", 10),
                              fg=C_TEXT_DIM, bg=C_SIDEBAR,
                              anchor="w", padx=14, pady=9)
        self._lbl.pack(fill="x")

        self._indicator = tk.Frame(self, bg=C_SIDEBAR, width=3)
        self._indicator.place(relx=0, rely=0, relheight=1)

        for widget in (self, self._lbl):
            widget.bind("<Button-1>", self._click)
            widget.bind("<Enter>",    self._hover_on)
            widget.bind("<Leave>",    self._hover_off)

    def _click(self, _=None):
        self._on_click(self._key)

    def _hover_on(self, _=None):
        if not self._active:
            self._lbl.configure(bg="#161b22", fg=C_TEXT)
            self.configure(bg="#161b22")

    def _hover_off(self, _=None):
        if not self._active:
            self._lbl.configure(bg=C_SIDEBAR, fg=C_TEXT_DIM)
            self.configure(bg=C_SIDEBAR)

    def set_active(self, active: bool):
        self._active = active
        if active:
            self._lbl.configure(fg=C_ACCENT, bg="#0d1117",
                                  font=("Segoe UI", 10, "bold"))
            self.configure(bg="#0d1117")
            self._indicator.configure(bg=C_ACCENT)
        else:
            self._lbl.configure(fg=C_TEXT_DIM, bg=C_SIDEBAR,
                                  font=("Segoe UI", 10))
            self.configure(bg=C_SIDEBAR)
            self._indicator.configure(bg=C_SIDEBAR)


# ── Main application window ────────────────────────────────────────────────────
class FIRDSPApp:
    """
    Root application controller.

    Layout:
        ┌─────────────┬──────────────────────────────────┐
        │  Sidebar    │  Content (page frames)            │
        │  (fixed)    │  (expand to fill)                 │
        └─────────────┴──────────────────────────────────┘
    """

    SIDEBAR_W = 210   # pixels

    def __init__(self):
        # ── Root window ────────────────────────────────────────────────────────
        self.root = ttk.Window(themename="darkly")
        self.root.title(
            "FIR Filter DSP Simulator  ·  KL University Hyderabad  ·  ECE")
        self.root.configure(bg=C_BG)

        # Centre on screen (1280 × 800 default)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        ww, wh = 1280, 800
        self.root.geometry(f"{ww}x{wh}+{(sw - ww) // 2}+{(sh - wh) // 2}")
        self.root.minsize(960, 640)

        # ── Shared application state (passed to all pages) ─────────────────────
        self.app_state: dict = {
            "t":             None,   # time axis  np.ndarray
            "fs":            1000.0, # sampling frequency
            "original":      None,   # original signal
            "noisy":         None,   # noisy signal
            "filtered":      None,   # filtered signal
            "filter_result": None,   # FIRFilterResult
        }

        # ── Show splash, then build UI ─────────────────────────────────────────
        self.root.withdraw()
        splash = SplashScreen(self.root)
        self.root.wait_window(splash)
        self.root.deiconify()

        self._build_layout()
        self._build_sidebar()
        self._build_pages()
        self._navigate("home")

    # ── Layout skeleton ────────────────────────────────────────────────────────
    def _build_layout(self):
        """Create sidebar strip and content area."""
        # Top title bar
        topbar = tk.Frame(self.root, bg="#010409", height=46)
        topbar.pack(side="top", fill="x")
        topbar.pack_propagate(False)

        tk.Label(topbar,
                 text="⚡  FIR Filter DSP Simulator",
                 font=("Segoe UI", 13, "bold"), fg=C_ACCENT,
                 bg="#010409").pack(side="left", padx=16, pady=8)

        tk.Label(topbar,
                 text="KL University Hyderabad  ·  ECE Dept  ·  Section 2",
                 font=FONT_SMALL, fg=C_TEXT_DIM,
                 bg="#010409").pack(side="right", padx=16)

        # Thin separator under top bar
        tk.Frame(self.root, bg=C_BORDER, height=1).pack(fill="x")

        # Body: sidebar + content
        body = tk.Frame(self.root, bg=C_BG)
        body.pack(fill="both", expand=True)

        # Sidebar frame (fixed width)
        self._sidebar = tk.Frame(body, bg=C_SIDEBAR,
                                  width=self.SIDEBAR_W)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)

        # Thin vertical separator
        tk.Frame(body, bg=C_BORDER, width=1).pack(side="left", fill="y")

        # Content area
        self._content = tk.Frame(body, bg=C_BG)
        self._content.pack(side="left", fill="both", expand=True)

    # ── Sidebar ────────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        """Populate sidebar with navigation buttons."""
        # Brand / logo area
        brand = tk.Frame(self._sidebar, bg=C_SIDEBAR, pady=14)
        brand.pack(fill="x")
        tk.Label(brand, text="🔬",
                 font=("Segoe UI", 22), fg=C_ACCENT, bg=C_SIDEBAR).pack()
        tk.Label(brand, text="DSP Lab",
                 font=("Segoe UI", 10, "bold"), fg=C_TEXT, bg=C_SIDEBAR).pack()
        tk.Label(brand, text="FIR Filter Simulator",
                 font=FONT_SMALL, fg=C_TEXT_DIM, bg=C_SIDEBAR).pack()

        tk.Frame(self._sidebar, bg=C_BORDER, height=1).pack(fill="x", pady=6)

        # Navigation buttons
        self._nav_buttons: dict[str, SidebarButton] = {}
        for label, key in MENU_ITEMS:
            btn = SidebarButton(self._sidebar, label, key,
                                on_click=self._navigate)
            btn.pack(fill="x", pady=1)
            self._nav_buttons[key] = btn

        # Bottom info
        tk.Frame(self._sidebar, bg=C_BORDER, height=1).pack(
            fill="x", side="bottom", pady=0)
        bottom = tk.Frame(self._sidebar, bg=C_SIDEBAR)
        bottom.pack(side="bottom", fill="x", pady=6)
        tk.Label(bottom, text="KL University\nHyderabad",
                 font=FONT_SMALL, fg=C_BORDER, bg=C_SIDEBAR,
                 justify="center").pack()

    # ── Pages ──────────────────────────────────────────────────────────────────
    def _build_pages(self):
        """Lazy-import and instantiate each page inside the content area."""
        from gui.home             import HomePage
        from gui.signal_generator import SignalGeneratorPage
        from gui.fir_designer     import FIRDesignerPage
        from gui.filter_simulator import FilterSimulatorPage
        from gui.frequency_analysis import FrequencyAnalysisPage
        from gui.window_comparison  import WindowComparisonPage
        from gui.dashboard          import DashboardPage
        from gui.report_export      import ReportExportPage
        from gui.about              import AboutPage

        self._pages: dict[str, tk.Frame] = {
            "home":       HomePage(self._content),
            "signal":     SignalGeneratorPage(self._content, self.app_state),
            "fir":        FIRDesignerPage(self._content, self.app_state),
            "simulation": FilterSimulatorPage(self._content, self.app_state),
            "frequency":  FrequencyAnalysisPage(self._content, self.app_state),
            "window":     WindowComparisonPage(self._content, self.app_state),
            "dashboard":  DashboardPage(self._content, self.app_state),
            "report":     ReportExportPage(self._content, self.app_state),
            "about":      AboutPage(self._content),
        }

        # Stack all pages in the same grid cell; show/hide via lift()
        for page in self._pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    # ── Navigation ─────────────────────────────────────────────────────────────
    def _navigate(self, key: str):
        """Switch the visible page and update the active sidebar button."""
        # Deactivate all buttons
        for k, btn in self._nav_buttons.items():
            btn.set_active(k == key)

        # Raise the requested page
        page = self._pages.get(key)
        if page:
            page.lift()
            page.focus_set()

    # ── Run ────────────────────────────────────────────────────────────────────
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        import matplotlib.pyplot as plt
        plt.close("all")
        self.root.destroy()


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        app = FIRDSPApp()
        app.run()
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        import traceback
        # Last-resort error display if the GUI itself fails to start
        try:
            import tkinter.messagebox as mb
            mb.showerror(
                "Startup Error",
                f"The application failed to start:\n\n{exc}\n\n"
                f"{traceback.format_exc()}")
        except Exception:
            print("FATAL:", exc)
            traceback.print_exc()
        sys.exit(1)
