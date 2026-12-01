# AudioFudge Python CLI Application

A modern, cross-platform Python CLI and TUI implementing classic and modern digital signal processing (DSP) algorithms from the following sources:
- Tom Erbe's historic macOS **SoundHack** (AudioFudge) application (binaural spatializer, spectral convolution, mutation, phase vocoder, etc.).
- Paul Nasca's extreme sound stretch (**Paulstretch**) algorithm.
- Øyvind Hammer's FFT-based spectral **Mammut** (Mammut) algorithm.
- **Composers Desktop Project (CDP)** DSP algorithms (formants, combine, texture, blur, distort).
- **SoX (Sound eXchange)** core DSP filters, effects, and restoration tools.
- Five circuit models of the **Moog Ladder Filter** (4-pole 24 dB/oct resonant LPF) from the [MoogLadders](https://github.com/ddiakopoulos/MoogLadders) reference collection (Krajeski/Stilson/MusicDSP/Improved: Unlicense; Huovilainen: LGPLv2.1 via CSound5).
- **Mutable Instruments Clouds** Eurorack firmware DSP algorithms (Dattorro plate reverb, Beat Cutter, Diffuser, Corrugator).
- Hayes Audio DSP plugins (**tape delay**, **compressor**, **multiband distortion**, **waveshaper**).
- Jezar at Dreampoint's **Freeverb** algorithm (Schroeder/Moorer reverb model).
- **Granular Synthesis** for time, pitch, and texture manipulation via micro-grains.
- FScape's spectral manipulation tools (zoom, contrast, spectralconvolve, spectralenvelope)
- **Sample Prep & Batch Utilities**: hybrid musical sample extraction (`extract`), acoustic/musical analysis (`analyze` for key, BPM, levels, and dual-mono), WAV ID3v2.4/`smpl` loop tagging (`tag`), and parallel directory batch processing (`batch` with predefined chains or random per-candidate effects).

It also includes **AutoFudge**, a random DSP wrapper script that chains multiple random DSP effects with dynamically generated envelopes.

This tool operates completely in the command-line, and runs on any modern OS supporting Python 3.

---

## Installation

This project uses [uv](https://docs.astral.sh/uv/) for dependency and virtual environment management.

1. Install runtime dependencies and the package into `.venv`:
   ```bash
   uv sync --no-dev
   ```
2. For development (includes `pytest`, `ruff`, and `mypy`):
   ```bash
   uv sync
   ```
3. Run the CLI/TUI via `uv run` (or activate `.venv`):
   ```bash
   uv run af
   ```
---

## Terminal User Interface (TUI)

If you run the `af` command with no arguments, it will automatically launch an interactive Terminal User Interface (TUI). From this dashboard, you can:
- View all available DSP algorithms (100+) grouped by category in a sidebar.
- Interactively configure parameters using custom checkboxes, dropdown menus, and text fields.
- Browse the filesystem using a built-in modal file selector to pick input/output audio files.
- Process audio in the background without locking up the UI, viewing status updates and error logging directly inside the terminal dashboard.

---

## Commands & Usage

All commands share a common interface exposed under the `audiofudge` executable. If you want to use the automated commandline tool instead of the interactive TUI, specify a subcommand. You can run `af --help` or `af <command> --help` to inspect arguments. `audiofudge` is also aliased to `af`

For a detailed description of each DSP function, including command-line flags, TUI parameters, and examples, please refer to [docs/functions.md](docs/functions.md).

