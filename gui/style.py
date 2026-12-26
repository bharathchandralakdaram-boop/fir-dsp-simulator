"""
gui/style.py
Shared styling constants and helper widgets for the FIR DSP application.
KL University Hyderabad – ECE Mini Project
"""

import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# ── Colour palette (dark engineering theme) ────────────────────────────────────
C_BG        = "#0d1117"   # window background
C_SIDEBAR   = "#010409"   # sidebar strip
C_CARD      = "#161b22"   # card / panel background
C_BORDER    = "#30363d"   # border / divider
C_TEXT      = "#e6edf3"   # primary text
C_TEXT_DIM  = "#8b949e"   # secondary / dim text
C_ACCENT    = "#58a6ff"   # primary accent (blue)
C_GREEN     = "#3fb950"   # success / good
C_ORANGE    = "#d29922"   # warning
C_RED       = "#f85149"   # error / danger
C_PURPLE    = "#bc8cff"   # info / alternate

# ── Font families ──────────────────────────────────────────────────────────────
FONT_TITLE  = ("Segoe UI", 18, "bold")
FONT_HEAD   = ("Segoe UI", 13, "bold")
FONT_SUB    = ("Segoe UI", 10, "bold")
FONT_BODY   = ("Segoe UI", 9)
FONT_MONO   = ("Consolas", 9)
FONT_SMALL  = ("Segoe UI", 8)

# ── Sidebar menu items  ────────────────────────────────────────────────────────
MENU_ITEMS = [
    ("🏠  Home",               "home"),
    ("📡  Signal Generator",   "signal"),
    ("🔧  FIR Filter Designer","fir"),
    ("⚡  Filtering Simulation","simulation"),
    ("📊  Frequency Analysis", "frequency"),
    ("🪟  Window Comparison",  "window"),
    ("📈  Performance Dashboard","dashboard"),
    ("📄  Export Report",      "report"),
    ("ℹ️  About Project",      "about"),
]


def themed_label(parent, text, font=FONT_BODY, fg=C_TEXT, **kw) -> tk.Label:
    return tk.Label(parent, text=text, font=font, fg=fg,
                    bg=kw.pop("bg", C_CARD), **kw)


def section_header(parent, text: str) -> tk.Label:
    lbl = tk.Label(parent, text=text, font=FONT_HEAD,
                   fg=C_ACCENT, bg=C_CARD, anchor="w")
    return lbl


def separator(parent, color=C_BORDER) -> tk.Frame:
    return tk.Frame(parent, bg=color, height=1)


def card_frame(parent, **kw) -> tk.Frame:
    kw.setdefault("bg", C_CARD)
    kw.setdefault("relief", "flat")
    kw.setdefault("bd", 0)
    return tk.Frame(parent, **kw)


def kpi_card(parent, title: str, value: str,
             color: str = C_ACCENT, width: int = 160) -> tk.Frame:
    frm = tk.Frame(parent, bg=C_CARD,
                   highlightbackground=color,
                   highlightthickness=1,
                   width=width)
    tk.Label(frm, text=title, font=FONT_SMALL, fg=C_TEXT_DIM,
             bg=C_CARD, wraplength=width - 10).pack(pady=(8, 0), padx=6)
    tk.Label(frm, text=value, font=("Segoe UI", 14, "bold"),
             fg=color, bg=C_CARD).pack(pady=(2, 8), padx=6)
    return frm


def make_scrolled_text(parent, height=12, **kw):
    frm = tk.Frame(parent, bg=C_CARD)
    txt = tk.Text(frm, bg="#0d1117", fg=C_TEXT,
                  font=FONT_MONO, height=height,
                  relief="flat", bd=0,
                  insertbackground=C_TEXT,
                  selectbackground=C_BORDER,
                  **kw)
    vsb = ttk.Scrollbar(frm, orient="vertical", command=txt.yview)
    txt.configure(yscrollcommand=vsb.set)
    txt.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    return frm, txt


def embed_figure(parent, fig, width=None, height=None) -> tk.Label:
    """Render a matplotlib Figure into a Tk Label using PIL."""
    import io
    from PIL import Image, ImageTk

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    buf.seek(0)
    img = Image.open(buf)
    if width and height:
        img = img.resize((width, height), Image.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    lbl = tk.Label(parent, image=photo, bg=C_BG, border=0)
    lbl.image = photo   # keep reference
    return lbl
