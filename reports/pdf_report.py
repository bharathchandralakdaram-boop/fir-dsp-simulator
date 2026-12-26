"""
reports/pdf_report.py
Professional PDF report generation using ReportLab.
KL University Hyderabad – ECE Mini Project
"""

import io
import os
import datetime
import numpy as np
from xml.sax.saxutils import escape
from core.metrics import format_metric

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                  TableStyle, PageBreak, HRFlowable,
                                  KeepTogether)
from reportlab.platypus import Image as RLImage
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


# ── Brand colours ──────────────────────────────────────────────────────────────
CLR_DARK   = colors.HexColor("#0d1117")
CLR_HEADER = colors.HexColor("#161b22")
CLR_ACCENT = colors.HexColor("#58a6ff")
CLR_GREEN  = colors.HexColor("#3fb950")
CLR_ORANGE = colors.HexColor("#d29922")
CLR_TEXT   = colors.HexColor("#e6edf3")
CLR_DIM    = colors.HexColor("#8b949e")


def _styles():
    base = getSampleStyleSheet()
    custom = {}
    custom["title"] = ParagraphStyle(
        "ReportTitle",
        fontSize=20, leading=26, alignment=TA_CENTER,
        textColor=CLR_ACCENT, spaceAfter=6,
        fontName="Helvetica-Bold"
    )
    custom["subtitle"] = ParagraphStyle(
        "SubTitle",
        fontSize=12, leading=16, alignment=TA_CENTER,
        textColor=CLR_TEXT, spaceAfter=4,
        fontName="Helvetica"
    )
    custom["section"] = ParagraphStyle(
        "Section",
        fontSize=13, leading=18, alignment=TA_LEFT,
        textColor=CLR_ACCENT, spaceBefore=12, spaceAfter=4,
        fontName="Helvetica-Bold"
    )
    custom["body"] = ParagraphStyle(
        "Body",
        fontSize=9, leading=14, alignment=TA_LEFT,
        textColor=colors.black, spaceAfter=4,
        fontName="Helvetica"
    )
    custom["mono"] = ParagraphStyle(
        "Mono",
        fontSize=8, leading=12, alignment=TA_LEFT,
        textColor=colors.HexColor("#333333"), spaceAfter=2,
        fontName="Courier"
    )
    return custom


def _make_header_table(styles):
    data = [
        [Paragraph("KL University Hyderabad", styles["subtitle"]),
         Paragraph("ECE Department", styles["subtitle"])],
        [Paragraph("FIR Filter DSP Simulator", styles["title"]),
         Paragraph(f"Report Date: {datetime.date.today()}", styles["body"])],
    ]
    tbl = Table(data, colWidths=[10.5 * cm, 6 * cm])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CLR_DARK),
        ("TEXTCOLOR",  (0, 0), (-1, -1), CLR_TEXT),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [CLR_DARK, CLR_HEADER]),
        ("BOX",        (0, 0), (-1, -1), 1, CLR_ACCENT),
        ("INNERGRID",  (0, 0), (-1, -1), 0.25, CLR_DIM),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return tbl


def _dict_table(data_dict: dict, styles, col_widths=None):
    col_widths = col_widths or [6.5 * cm, 10 * cm]
    rows = [[Paragraph(escape(str(k)), styles["body"]),
             Paragraph(escape(str(v)), styles["mono"])]
            for k, v in data_dict.items()]
    tbl = Table(rows, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1),
         [colors.HexColor("#f5f5f5"), colors.white]),
        ("BOX",       (0, 0), (-1, -1), 0.5, colors.grey),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
        ("FONTSIZE",  (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return tbl


def _fig_to_image(fig, width_cm=16, max_height_cm=9) -> RLImage:
    """Convert matplotlib figure to ReportLab Image, height-capped to fit page."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    buf.seek(0)
    from PIL import Image as PILImage
    pil = PILImage.open(buf)
    pw, ph = pil.size
    aspect = ph / pw
    w = width_cm * cm
    h = w * aspect
    max_h = max_height_cm * cm
    if h > max_h:
        h = max_h
        w = h / aspect
    buf.seek(0)
    return RLImage(buf, width=w, height=h)


def generate_pdf(filepath: str, state: dict,
                 metrics_dict: dict = None,
                 window_results: dict = None):
    """
    Build a professional PDF report from the application state.

    Args:
        filepath:       Output .pdf path
        state:          app_state dict
        metrics_dict:   optional FilterMetrics.to_dict()
        window_results: optional dict of window_name -> FIRFilterResult
    """
    doc = SimpleDocTemplate(
        filepath, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )
    styles = _styles()
    story = []

    # ── Cover / Header ─────────────────────────────────────────────────────────
    story.append(_make_header_table(styles))
    story.append(Spacer(1, 0.3 * cm))
    story.append(HRFlowable(width="100%", thickness=1,
                             color=CLR_ACCENT, spaceAfter=6))

    story.append(Paragraph(
        "Design and Analysis of Linear Phase FIR Filters<br/>"
        "for Signal Processing Applications",
        styles["title"]))
    story.append(Paragraph(
        "B.Tech ECE Mini Project  ·  Review-4 Final Demonstration",
        styles["subtitle"]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5,
                             color=CLR_DIM, spaceAfter=6))

    # Project info table
    project_info = {
        "University":   "KL University Hyderabad, Aziznagar Campus",
        "Department":   "Electronics & Communication Engineering (ECE)",
        "Section":      "2",
        "Project Guides": "Dr. Jitendra Sharma, Dr. Vivek Pathak",
        "Team Members": ("2510040033 – S. Shreyansh Rao  |  "
                         "2510040077 – T. Ashrith Reddy  |  "
                         "2510040010 – G. Hari Chandra Reddy  |  "
                         "2510040031 – L. Bharath Chandra"),
        "Generated":    datetime.datetime.now().strftime("%d %B %Y  %H:%M:%S"),
    }
    story.append(_dict_table(project_info, styles))
    story.append(Spacer(1, 0.4 * cm))

    # ── Filter Parameters ──────────────────────────────────────────────────────
    story.append(Paragraph("1. Filter Design Parameters", styles["section"]))
    fr = state.get("filter_result")
    if fr:
        spec = fr.spec
        filter_params = {
            "Filter Type":        spec.filter_type.capitalize(),
            "Window Function":    spec.window.capitalize(),
            "Filter Order":       str(spec.order),
            "Sampling Frequency": f"{spec.fs} Hz",
            "Cutoff Frequency":   f"{spec.cutoff} Hz",
            "High Cutoff":        f"{spec.cutoff_high} Hz",
            "Kaiser Beta":        str(spec.kaiser_beta),
            "No. of Taps":        str(len(fr.coefficients)),
            "Design Time":        f"{fr.design_time_ms:.3f} ms",
        }
        story.append(_dict_table(filter_params, styles))
    else:
        story.append(Paragraph("No filter design available.", styles["body"]))

    story.append(Spacer(1, 0.3 * cm))

    # ── Performance Metrics ────────────────────────────────────────────────────
    story.append(Paragraph("2. Performance Metrics", styles["section"]))
    if metrics_dict:
        story.append(_dict_table(metrics_dict, styles))
    elif fr:
        perf = {
            "Passband Ripple":     f"{fr.passband_ripple_db:.4f} dB",
            "Stopband Attenuation": f"{fr.stopband_atten_db:.2f} dB",
            "Transition Width":    format_metric(fr.transition_width_hz, 2, " Hz"),
        }
        story.append(_dict_table(perf, styles))
    else:
        story.append(Paragraph("No metrics available.", styles["body"]))

    story.append(Spacer(1, 0.3 * cm))

    # ── Frequency Response Plot ────────────────────────────────────────────────
    if fr:
        story.append(Paragraph("3. Frequency Response", styles["section"]))
        try:
            import matplotlib.pyplot as plt
            from core.plotting import make_frequency_response_figure
            fig = make_frequency_response_figure(
                fr.w, fr.magnitude_db, fr.phase_deg, fr.group_delay)
            story.append(_fig_to_image(fig, width_cm=16))
            plt.close(fig)
        except Exception:
            story.append(Paragraph("(Plot unavailable)", styles["body"]))

    story.append(Spacer(1, 0.3 * cm))

    # ── Signal Comparison ──────────────────────────────────────────────────────
    original = state.get("original")
    noisy    = state.get("noisy")
    filtered = state.get("filtered")
    t        = state.get("t")

    if original is not None and t is not None:
        story.append(Paragraph("4. Signal Analysis", styles["section"]))
        try:
            from core.plotting import make_signal_figure
            fig = make_signal_figure(t, original, noisy, filtered)
            story.append(_fig_to_image(fig, width_cm=16))
            plt.close(fig)
        except Exception:
            story.append(Paragraph("(Signal plot unavailable)", styles["body"]))

    story.append(Spacer(1, 0.3 * cm))

    # ── Window Comparison ──────────────────────────────────────────────────────
    if window_results:
        story.append(PageBreak())
        story.append(Paragraph("5. Window Function Comparison", styles["section"]))
        try:
            from core.plotting import make_window_comparison_figure
            fig = make_window_comparison_figure(window_results)
            story.append(_fig_to_image(fig, width_cm=16))
            plt.close(fig)
        except Exception:
            story.append(Paragraph("(Window comparison plot unavailable)", styles["body"]))

        # Metrics table
        rows = [["Window", "Passband Ripple (dB)", "Stopband Atten (dB)",
                 "Taps", "Design Time (ms)"]]
        for name, res in window_results.items():
            rows.append([
                name.capitalize(),
                f"{res.passband_ripple_db:.4f}",
                f"{res.stopband_atten_db:.2f}",
                str(len(res.coefficients)),
                f"{res.design_time_ms:.3f}",
            ])
        rows[0] = [Paragraph(escape(x), styles["body"]) for x in rows[0]]
        tbl = Table(rows, colWidths=[3.3 * cm] * 5)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), CLR_ACCENT),
            ("TEXTCOLOR",  (0, 0), (-1, 0), colors.white),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.HexColor("#f5f5f5"), colors.white]),
            ("BOX",       (0, 0), (-1, -1), 0.5, colors.grey),
            ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
            ("ALIGN",     (0, 0), (-1, -1), "CENTER"),
            ("FONTSIZE",  (0, 0), (-1, -1), 9),
        ]))
        story.append(Spacer(1, 0.2 * cm))
        story.append(tbl)

    # ── Conclusion ─────────────────────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("6. Conclusion", styles["section"]))
    conclusion = []
    if fr:
        conclusion.append(
            f"The selected {fr.spec.window} {fr.spec.filter_type} filter has "
            f"{len(fr.coefficients)} taps. Measured transition width: "
            f"{format_metric(fr.transition_width_hz, 2, ' Hz')}; "
            f"stopband attenuation over the specified mask: "
            f"{format_metric(fr.stopband_atten_db, 2, ' dB')}.")
    if metrics_dict:
        conclusion.append("Delay-aligned experiment: SNR before/after "
            f"{metrics_dict.get('SNR Before (dB)', 'N/A')} / "
            f"{metrics_dict.get('SNR After (dB)', 'N/A')} dB; "
            f"MSE {metrics_dict.get('MSE', 'N/A')}; "
            f"compared samples {metrics_dict.get('Compared Samples', 'N/A')}.")
    if window_results:
        valid = [(n, r) for n, r in window_results.items()
                 if np.isfinite(r.stopband_atten_db)]
        if valid:
            name, result = max(valid, key=lambda pair: pair[1].stopband_atten_db)
            conclusion.append(f"For this specification only, {name} has the highest "
                f"measured stopband attenuation ({result.stopband_atten_db:.2f} dB).")
    if not conclusion:
        conclusion.append("No experiment data was available at export time.")
    conclusion.append("Window choice depends on the particular filter and trade-offs; "
                      "missing metrics are reported as N/A.")
    story.append(Paragraph(escape(" ".join(conclusion)), styles["body"]))

    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5,
                             color=CLR_DIM, spaceAfter=6))
    story.append(Paragraph(
        "KL University Hyderabad  ·  ECE Department  ·  FIR Filter DSP Simulator  ·  "
        f"{datetime.date.today().year}",
        ParagraphStyle("Footer", fontSize=8, alignment=TA_CENTER,
                       textColor=colors.grey)))

    doc.build(story)
    return filepath
