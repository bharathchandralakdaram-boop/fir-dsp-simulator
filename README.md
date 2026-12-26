# FIR DSP Simulator

An interactive Python-based DSP simulator for designing and analyzing linear-phase FIR filters using windowing techniques, frequency analysis, signal visualization and performance benchmarking.

Developed as a group B.Tech Electronics and Communication Engineering (ECE) mini-project at KL University Hyderabad, Aziznagar Campus.

## Features

- Generate sine, cosine, square, triangle and composite test signals; add Gaussian or uniform/random noise.
- Design low-pass, high-pass, band-pass and band-stop FIR filters using Hann (Hanning), Hamming, Blackman and Kaiser windows.
- Configure filter order, sampling frequency, cutoff frequencies and Kaiser beta.
- Visualize magnitude, phase, group delay, impulse and step responses, filter coefficients and zeros.
- Apply causal FIR filtering using SciPy and inspect original, noisy and filtered signals.
- Explore FFT, Welch power spectral density and spectrograms.
- Compare window responses and view a performance dashboard with design-time and signal-error metrics.
- Export PDF reports, CSV data and PNG plots. Interactive tap and signal-flow animations visualize full-filter convolution and causal output.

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

Clone the repository and open its directory:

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

The cutoff must lie strictly between 0 and the Nyquist frequency (half the sampling frequency). For band filters the low cutoff must be below the high cutoff. Filter order N (1–256) produces N+1 coefficients; high-pass and band-stop filters in this implementation require even order. Use the same sampling frequency for the signal and filter. Signal records are limited to 2–200,000 samples for interactive responsiveness.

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
│   ├── test_dsp.py         # Numerical and export regression checks
│   ├── test_reliability.py # Delay, validation and animation data
│   └── test_gui_smoke.py   # Optional desktop smoke test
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

The 14 headless tests cover the 16 filter/window combinations, filter validity, FFT amplitude, group-delay frequency grid, short spectrograms, delay-compensated metrics, measured transitions, full-tap convolution, animation frame data and PDF generation.

For the optional desktop smoke test (requires Tk, ttkbootstrap and a display; skipped otherwise):

```bash
python -m unittest discover -s tests -p test_gui_smoke.py -v
```

## Example output

![Actual magnitude, phase and group-delay plot from the simulator](docs/example-response.png)

Example generated with an order-64 Hamming low-pass FIR filter (1 kHz sample rate, 100 Hz cutoff). This is real program output, not a screenshot of the desktop interface.

## Accuracy and limitations

- Performance metrics compare matching reference samples after compensating for nominal FIR delay and discarding the startup transient. Half-sample delays use 2× polyphase interpolation with additional edge trimming; this is an approximation particularly near Nyquist.
- Output waveforms remain causal and intentionally show physical filter latency. Error-power reduction includes any change to desired signal content, not only noise. A noiseless or too-short record has undefined metrics marked N/A; perfect nonzero reference reconstruction has infinite SNR.
- Transition width is measured by interpolating the nearest -3 dB and -30 dB response crossings around each design edge. For two-edge filters, the widest edge is reported; missing crossings are N/A. Passband ripple and stopband attenuation use a fixed 15% adjacent-band margin, independent of the selected window. These are educational measurement conventions, not guaranteed engineering specifications.
- The reported design time is coefficient calculation time, not filtering runtime. The nominal group delay is N/2 samples; group delay at spectral nulls is undefined.
- Tap animation displays up to 16 products at once but computes output with every coefficient. The flow animation shows causal output and input-minus-output, not isolated removed noise.
- Uniform and random noise modes use amplitude; Gaussian noise uses a target SNR. Square and triangle waves can include aliased harmonics at limited sampling rates.
- PDF generation and animation figure data have been tested headlessly. Interactive Tk windows and CSV/PNG buttons still require verification on a desktop with dependencies installed.

See [the source review](docs/REVIEW.md) for measurement details and testing notes.

## Team and acknowledgement

- S. Shreyansh Rao — 2510040033
- T. Ashrith Reddy — 2510040077
- G. Hari Chandra Reddy — 2510040010
- L. Bharath Chandra — 2510040031

Project guides: Dr. Jitendra Sharma and Dr. Vivek Pathak.

KL University Hyderabad, Aziznagar Campus · Department of Electronics and Communication Engineering · Section 2.

## License

No license was included in the original archive. Obtain team agreement before selecting a license for redistribution.
