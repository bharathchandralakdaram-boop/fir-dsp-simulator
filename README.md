# FIR DSP Simulator

An educational Python desktop application for designing, simulating and analyzing linear-phase finite impulse response (FIR) filters using the window method.

Developed as a group B.Tech Electronics and Communication Engineering (ECE) mini-project at KL University Hyderabad, Aziznagar Campus.

## Features

- Generate sine, cosine, square, triangle and composite test signals; add Gaussian or uniform/random noise.
- Design low-pass, high-pass, band-pass and band-stop FIR filters using Hann (Hanning), Hamming, Blackman and Kaiser windows.
- Configure filter order, sampling frequency, cutoff frequencies and Kaiser beta.
- Visualize magnitude, phase, group delay, impulse and step responses, filter coefficients and zeros.
- Apply causal FIR filtering using SciPy and inspect original, noisy and filtered signals.
- Explore FFT, Welch power spectral density and spectrograms.
- Compare window responses and view a performance dashboard with design-time and signal-error metrics.
- Export PDF reports, CSV data and PNG plots. Experimental tap and signal-flow animations are also included.

## Technology stack

| Technology | Purpose |
|---|---|
| Python 3.12 (recommended) | Application logic |
| Tkinter and ttkbootstrap | Desktop interface |
| NumPy | Signal arrays and numerical operations |
| SciPy | FIR design, filtering and spectral analysis |
| Matplotlib | Graphs and animations |
| ReportLab and Pillow | PDF reports and figure/image handling |

This is a local desktop application, not a web application. It does not require an API key, database or cloud service.

## Getting started

Install Python 3.12 with Tk support. On Debian/Ubuntu, if your Python installation lacks Tk, install the matching Tk package (typically `sudo apt install python3-tk`). On Windows, use a Python installation with Tcl/Tk support.

Clone the repository after the proposed source layout is published, or extract the prepared source package and open its directory:

```bash
git clone https://github.com/bharathchandralakdaram-boop/fir-dsp-simulator.git
cd fir-dsp-simulator
python -m venv .venv
```

Activate the environment.

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install and launch:

```bash
python -m pip install -r requirements.txt
python main.py
```

Use `python3` instead of `python` if that is your system's Python command. The application needs a graphical desktop session. Verify Tk is installed with `python -m tkinter`.

## Example experiment

1. Open **Signal Generator**. Choose a sine wave at 50 Hz with amplitude 1, sampling frequency 1,000 Hz and duration 1 second. Select Gaussian noise with target SNR 10 dB.
2. Click **Generate Signal**, then **Save to State**.
3. Open **FIR Designer**. Choose Low Pass, Hamming, order 64, sampling frequency 1,000 Hz and cutoff 100 Hz.
4. Click **Design Filter**, then **Save Filter**. Review the frequency response and coefficients.
5. Open **Filtering Simulation** and run filtering.
6. Use **Frequency Analysis** and **Window Comparison** to inspect the spectral characteristics and compare windows. Use the dashboard or export panel as needed.

The cutoff must lie strictly between 0 and the Nyquist frequency (half the sampling frequency). For band filters the low cutoff must be below the high cutoff. Filter order N produces N+1 coefficients; high-pass and band-stop filters in this implementation require even order. Use the same sampling frequency for the signal and filter.

For the example, the causal 65-tap filter has a nominal delay of 32 samples (32 ms at 1 kHz). The spectral plots and magnitude responses are useful for interpreting the filter behavior. See the accuracy notes below before interpreting the dashboard scores.

## Repository structure

```text
fir-dsp-simulator/
├── main.py                 # Application entry point and navigation
├── core/                   # DSP design, signals, FFT, metrics and plots
│   ├── fir_filters.py
│   ├── signal_utils.py
│   ├── frequency_tools.py
│   ├── metrics.py
│   ├── plotting.py
│   └── animations.py
├── gui/                    # Tkinter pages and shared visual styles
├── reports/                # PDF report builder
│   └── pdf_report.py
├── tests/
│   └── test_dsp.py         # Numerical and export regression checks
├── docs/
│   └── REVIEW.md           # Audit and remaining limitations
├── requirements.txt
├── .gitignore
└── README.md
```

## Tests

Run the headless regression checks (a GUI display is not required):

```bash
python -m unittest discover -s tests -v
```

The checks cover all sixteen filter/window combinations, coefficient symmetry and selected pass/stop frequencies, validation, FFT amplitude, group-delay frequency grid, short spectrograms, filtering and PDF creation. The GUI itself requires a separate interactive smoke test.

## Accuracy and limitations

- The application currently compares the delayed causal output with the undelayed reference in its SNR/MSE/RMSE and noise-reduction metrics. These results include phase delay and startup transients; they should not be interpreted as pure noise-reduction measurements.
- Reported passband ripple and stopband attenuation use approximate frequency masks. The displayed transition width is a heuristic, not an independently measured -3 dB/-30 dB width.
- The reported execution-time metric is coefficient design time, not filtering runtime.
- The tap animation displays only the first 16 coefficients, so it is not a complete convolution of longer filters. Animations need desktop validation.
- Uniform and random noise modes use amplitude, while Gaussian noise uses target SNR; random realizations vary.
- PDF generation has been tested headlessly. CSV and PNG action buttons and GUI workflows have not been interactively verified. The PDF uses a fixed conclusion; read the actual experiment values rather than treating its conclusion as an automatic ranking.

See [the source review](docs/REVIEW.md) for remaining work.

## Team and acknowledgement

- S. Shreyansh Rao — 2510040033
- T. Ashrith Reddy — 2510040077
- G. Hari Chandra Reddy — 2510040010
- L. Bharath Chandra — 2510040031

Project guides: Dr. Jitendra Sharma and Dr. Vivek Pathak.

KL University Hyderabad, Aziznagar Campus · Department of Electronics and Communication Engineering · Section 2.

## License

No license was included in the original archive. Obtain team agreement before selecting a license for redistribution.
