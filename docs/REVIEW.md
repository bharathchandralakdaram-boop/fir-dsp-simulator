# Source review and proposed changes

Review of `fir_dsp_simulator.zip` from the repository's main branch.
Git blob: `aa1c3d49610b574aa908dc01da1b32ee5308295f`.

## Original source observations

The archive contained a Python entry point, nine GUI pages plus shared styling, six DSP utility modules, a PDF report builder, dependency manifest and README. It also contained empty directories with literal brace-expansion syntax. No tests, actual screenshots or license were included.

Original headless run in Python 3.12.16 (NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8, ReportLab 4.4.10, Pillow 13.0.0):

- All Python files compiled.
- 12/16 filter/window pairs successfully produced symmetric coefficients; all four high-pass designs failed because the implementation passed an even number of taps to SciPy's high-pass FIR design.
- A seeded 50 Hz signal, 1 kHz sampling, Hamming low-pass order 64, cutoff 100 Hz, achieved input SNR 10.19 dB. The original unaligned SNR was -5.48 dB, while shifting by 32 samples gave 17.56 dB on the overlapping segment. This is a concrete demonstration of the delay problem.
- FFT doubled the DC term and omitted the Nyquist bin. A 3-sample spectrogram failed.
- Group delay used a radians grid with SciPy's Hz parameter, then relabeled it as Hz.
- The original PDF generator wrote a valid PDF header and a nonempty PDF (531,748 bytes); no visual review was performed.
- Running main.py stopped at import because ttkbootstrap is not installed in the audit environment; there is no graphical display. This is an environment limitation, not evidence of a defect in ttkbootstrap.

## Prepared locally (not published)

- Unpacked source directly into the root and its existing coherent core/gui/reports modules.
- Replaced README, added .gitignore and tests. Removed Plotly, Pandas and Kaleido from dependencies because the Python source did not use them. Removed matching unused claims from the About page.
- Configured firwin with valid numtaps and explicit Hz units. Preserved requested order rather than silently changing it, and validated filter types/windows/cutoffs/order/beta.
- Corrected real FFT scaling and Nyquist handling, group-delay frequency units, and short spectrogram handling.
- Patched dashboard and metrics CSV fallbacks for explicitly None filtered data.
- Invalidate filtered state when a new signal/filter is saved, save actual generator sampling rate, guard sampling mismatch in filtering, and use shared state for signal-flow animation.
- Added six headless regression tests, including all sixteen window/filter pairings and PDF file creation. All passed in the audit runtime. GUI-related changes are code-reviewed only, not interactively tested.

## Issues remaining after the first review (historical)

| Priority | Location | Concern / next step |
|---|---|---|
| High | core/metrics.py | Align the clean reference and causal filtered signal, exclude startup transients, handle fractional delay and report an appropriate error metric. |
| High | core/animations.py, gui/filter_simulator.py, core/plotting.py, reports/pdf_report.py, gui/report_export.py | GUI animations run in background threads and switch Matplotlib backends globally. Consolidate backend management and use Tk's main thread. Compute convolution using all taps; display a subset separately if needed. Reset repeat frames. |
| Medium | core/fir_filters.py | Transition width is heuristic, not measured. Define pass/stop thresholds, compute actual crossings, distinguish unavailable responses. |
| Medium | core/metrics.py | Execution time is design time; rename or separately time filtering. Average group delay over valid passband points rather than near spectral nulls. |
| Medium | core/signal_utils.py, gui/signal_generator.py | Validate finite positive sampling and duration and nonempty bounded sample sizes; build time axis using n/fs and validate frequencies. |
| Medium | gui/dashboard.py, gui/report_export.py | Extend sampling-frequency consistency checks across benchmarking and export paths; run complete desktop smoke test for state changes and export. |
| Medium | reports/pdf_report.py | Replace fixed conclusion with experiment-specific results; visually review report and table widths. |
| Low | Project docs | Add real GUI screenshots, demo recording, CI and release packaging after interactive validation. Confirm license, dated academic details and team consent before changing credits. |

No remote GitHub changes, branch, PR or deletion have been made. The original ZIP was kept intact. The proposed package is a review candidate, not a claim of a fully production-ready application.

## Follow-up reliability update

The second review fixes the delay-sensitive metrics, actual transition-width measurement, coefficient timing label, nominal group delay, signal input validation, sample clock, sampling-rate guard, and misleading fixed PDF conclusion. Animations now use Tk's main thread and explicit FigureCanvasTkAgg, calculate all taps, avoid global backend changes, and reset their data on repeat. The dashboard ranks windows by minimum aligned MSE; undefined measures are N/A. Impulse/step plots show complete responses. The README documents measurement conventions and limits.

Fourteen headless tests passed in Python 3.12, including integer and fractional delay alignment, no-noise/short-signal cases, measured response crossings, signal validation, all-tap animation frame calculations and full signal-flow reveal. The optional desktop smoke test is provided but was skipped in the audit runtime, which lacks a display and ttkbootstrap. The original ZIP remains unchanged. Remaining items: perform interactive desktop and export QA, record genuine GUI screenshots, confirm license with team, and consider CI and release packaging.

The numerical example uses a 50 Hz clean sine and a deterministic 350 Hz interference tone at 1 kHz, with a 100 Hz Hamming low-pass filter, order 64. The aligned experiment reports SNR before about 7.97 dB, SNR after about 70.89 dB, and 936 compared samples. Values depend on the input and should not be treated as general guarantees.
