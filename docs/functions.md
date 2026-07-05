# AudioFudge DSP Functions & Usage Guide

This document describes each DSP function available in the AudioFudge Python application, including their command-line flags, example usages, and potential issues.

## Effect Source Index

Every TUI effect is listed below with its original source family.

- SoundHack (ported in AudioFudge): `pvoc`, `binaural`, `convolve`, `mutate`, `ringmod`, `dynamics`, `chebyshev`, `decimate`, `matrix`, `delay`, `pitchdelay`, `bubbler`, `morphfilter`, `compand`, `resample`, `reverse`, `mono2stereo`, `stereo2mono`, `stereo_width`, `pitchshift`, `recombine`, `stitch`, `fracture`, `amplitude`
- Paulstretch (Nasca Octavian Paul): `paulstretch`
- CDP (Composers Desktop Project): `cdp_distort`, `cdp_blur`, `cdp_formants`, `cdp_combine`, `cdp_texture`
- HyperMammut (HM) family: `mammut`, `mammut_combsplit`, `mammut_split_real_imag`, `mammut_multiply`, `image2sound2image`
- Moog Ladder Filters (MoogLadders by ddiakopoulos): `moog_ladder`
- Classical Reverb Models (reverb-algorithms / FDN): `moorer_reverb`, `fdn_reverb`
- Hayes Audio DSP Plugins (HayesPlugins): `tape_delay`, `compressor`, `multiband_distortion`, `waveshaper`
- SoX family: `sox_lowpass`, `sox_highpass`, `sox_equalizer`, `sox_tremolo`, `sox_overdrive`, `sox_echo`, `sox_reverb`, `sox_flanger`, `sox_chorus`, `sox_phaser`, `sox_allpass`, `sox_bandpass`, `sox_bandreject`, `sox_bass`, `sox_treble`, `sox_biquad`, `sox_deemph`, `sox_riaa`, `sox_dcshift`, `sox_contrast`, `sox_hilbert`, `sox_echoes`, `sox_mcompand`, `sox_noiseprof`, `sox_noisered`, `sox_pad`, `sox_repeat`, `sox_fade`, `sox_silence`, `sox_trim`, `sox_oops`, `sox_speed`, `sox_sinc`

---

## Envelope Shapes

Many parameters accept a dynamic `shape:value` envelope string instead of a static number. The envelope is evaluated over the duration of the audio file and resampled to the required number of frames.

**Syntax:**
```
shape:value        # e.g. linear_rise:2000.0
shape_inv:value    # inverted form of any shape
```

**Available shapes:**

| Shape | Description |
|---|---|
| `none` (or omit) | Flat (constant value) |
| `linear_rise` | Linearly rises from `0` to `value` |
| `linear_fall` | Linearly falls from `value` to `0` |
| `parabolic` | Rises and falls in a parabolic arc (peak in centre) |
| `sine` | One full sine cycle oscillation |
| `triangle` | Triangle wave (rise then fall linearly) |
| `sigmoid` / `smoothstep` / `s_curve` | S-curve smooth transition |
| `exponential_decay` / `exponential` / `decay` | Exponential decay from `value` |
| `exponential_rise` / `rise` | Exponential attack to `value` |
| `logarithmic` | Logarithmic rise to `value` |
| `random` | Random uniform noise in `[0, value]` (seeded) |
| `bounce` | Exponentially decaying cosine oscillation |
| `audio_file` | **Loads an audio file and uses its amplitude envelope as the modulator.** |

**`audio_file` shape:**

The `audio_file` shape loads any audio file, mixes it to mono, takes the absolute amplitude, resamples it to the parameter timeline, and peak-normalises it to `[0..1]`. The value field is the **file path**:

```bash
# Use the amplitude envelope of lfo.wav to modulate the filter cutoff
af moog-ladder in.wav out.wav --cutoff "audio_file:/path/to/lfo.wav"

# With a scale factor (multiply the [0..1] envelope by 4000)
af moog-ladder in.wav out.wav --cutoff "audio_file:/path/to/lfo.wav:4000.0"

# Inverted
af moog-ladder in.wav out.wav --cutoff "audio_file_inv:/path/to/lfo.wav:4000.0"
```

In the **TUI**, select `audio_file` from the envelope shape dropdown and click the **Browse** button in the value row to pick the modulator file.

> **Note:** The file path is the modulator, not the main input file. Any audio format supported by `soundfile` / libsndfile is accepted (WAV, AIFF, FLAC, etc.).

---

### Amplitude (`amplitude`)
Adjusts the volume/amplitude of an audio file in dB using static values or dynamic parameter envelopes, with optional peak normalization to 0dB.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gain`: Volume gain adjustment in dB. Supports floats (static dB) or `shape:val` envelope strings (e.g. `linear_fall:6.0`). Default is `0.0`.
  * `--normalize/--no-normalize`: Enable peak normalization to 0dB. Default is `--no-normalize`.
  * `--loudness`: Apply ISO 226 equal-loudness curve matching the gain change (refilters frequency response to match human hearing curves). Optional flag.
  * `--ref-level`: Reference level in phons for the equal-loudness contour calculation. Default is `65.0`.

* **Example usages:**
  * Boost the volume of an audio file by 6dB:
    ```bash
    af amplitude input.wav output.wav --gain 6.0
    ```
  * Fade out the volume from +0dB down to -60dB:
    ```bash
    af amplitude input.wav output.wav --gain linear_fall:-60.0
    ```
  * Normalize the peak amplitude of an audio file:
    ```bash
    af amplitude input.wav output.wav --gain 0.0 --normalize
    ```

---

### Auto Tune (`auto-tune`)
Auto Tune effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--scale TEXT              Scale`
  * `--depth TEXT              Depth or shape:val envelope`
  * `--correction-window TEXT  Correction Window or shape:val envelope`

* **Example usage:**
  ```bash
  af auto-tune input.wav output.wav
  ```

### Beat Cutter (`clouds-beatcutter`)
A looping delay and segment slicer. Slices the audio buffer window into regular subdivisions, looping them with support for speed sweeps, reverse playback, and manual scratching.

* **Command Syntax:**
  ```bash
  af clouds-beatcutter input.wav output.wav [options]
  ```
* **Parameters:**
  * `--loop-len-ms`: The total length of the loop window segment in milliseconds (default `1000.0`).
  * `--slice-count`: Number of subdivision slices inside the loop window (default `8`).
  * `--speed`: Playback speed factor (default `1.0`, supports envelopes).
  * `--reverse`: Play subdivisions backward (flag).
  * `--scratch`: Manual scrubbing position sweep factor (`0.0` to `1.0`, default `0.0`, supports envelopes).

---

### Binaural Spatializer (`binaural`)
Spatializes mono sound sources in 3D space using historic Head-Related Transfer Functions (HRTFs) from the AudioFudge dataset. Supports stationary angles and dynamic trajectories.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the mono input audio file.
  * `OUTPUT_PATH`: Path to the stereo output audio file.
  * `-a, --angle`: Fixed azimuth angle in degrees (`0` to `360`). Default is `0.0`.
  * `-e, --elevation`: Elevation level. Choices: `elevated`, `ear_level`, `lowered`. Default is `ear_level`.
  * `-t, --trajectory`: Path to a text file containing an angle sequence (one angle per line) for dynamic panning.
  * `--normalize / --no-normalize`: Normalize output to prevent clipping. Default is `--normalize`.
  * `--earwax`: Apply earwax headphone crosstalk correction filter to simulate speaker listening. Optional flag.

* **Example usages:**
  * Position a sound at $90^{\circ}$ (directly to the right) at ear level:
    ```bash
    af binaural mono_input.wav stereo_output.wav --angle 90 --elevation ear_level
    ```
  * Pan a sound dynamically using a trajectory script:
    ```bash
    af binaural mono_input.wav stereo_output.wav --trajectory trajectory.txt
    ```

* **Potential Issues:**
  * Input audio **must be mono**. If a stereo file is passed, it will be automatically mixed down to mono prior to processing.
  * Dynamic trajectories can sound jittery if the trajectory file contains sudden large angle steps. Ensure transitions between angles are smoothed out.

---

### CDP Extend (`cdp extend`)
CDP extend: extends the duration of a sound by iterating or zigzagging grains.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Extension mode (`iterate` or `zigzag`). Default `iterate`.
  * `--factor`: Time extension factor. Default `2.0`.
  * `--grain-size-ms`: Grain size in ms. Default `50.0`.

* **Example usage:**
  ```bash
  af cdp extend input.wav output.wav --mode zigzag --factor 3.0 --grain-size-ms 60.0
  ```

### CDP Filter (`cdp filter`)
CDP filter: sweeping spectral filter over time.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--filter-type`: Filter type (`bandpass`, `notch`). Default `bandpass`.
  * `--start-hz`: Start frequency in Hz. Default `200.0`.
  * `--end-hz`: End frequency in Hz. Default `2000.0`.
  * `--fft-size`: FFT size. Default `2048`.

* **Example usage:**
  ```bash
  af cdp filter input.wav output.wav --filter-type bandpass --start-hz 500.0 --end-hz 1500.0
  ```

### CDP Focus (`cdp focus`)
CDP focus: increases the magnitude of dominant spectral peaks while suppressing weaker bins.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Focus mode. Default `focus`.
  * `--intensity`: Intensity of the focus. Default `2.0`.
  * `--fft-size`: FFT size. Default `1024`.

* **Example usage:**
  ```bash
  af cdp focus input.wav output.wav --intensity 3.5
  ```

### CDP Hilite (`cdp hilite`)
CDP hilite: analyzes the spectrum and leaves only a specific number of the loudest frequency tracks.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Hilite mode. Default `trace`.
  * `--num-tracks`: Number of tracks to keep. Default `10`.
  * `--fft-size`: FFT size. Default `2048`.

* **Example usage:**
  ```bash
  af cdp hilite input.wav output.wav --num-tracks 5
  ```

### CDP Morph (`cdp morph`)
CDP morph: morphs one sound into another over time via spectral cross-synthesis.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the first input audio file.
  * `INPUT_PATH2`: Path to the second input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--morph-type`: Morph interpolation type (`linear`, `exponential`). Default `linear`.
  * `--fft-size`: FFT size. Default `2048`.

* **Example usage:**
  ```bash
  af cdp morph input.wav ambient.wav output.wav --morph-type linear
  ```
### CDP Pitch (`cdp pitch`)
CDP pitch: transposes the pitch of the audio using a time-domain granular approach.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Pitch mode. Default `transp`.
  * `--semitones`: Pitch shift in semitones. Default `2.0`.
  * `--grain-size-ms`: Grain size in ms. Default `30.0`.

* **Example usage:**
  ```bash
  af cdp pitch input.wav output.wav --mode transp --semitones -5.0 --grain-size-ms 25.0
  ```

### CDP Pvoc (`cdp pvoc`)
CDP pvoc: acts as a spectral extractor or brick-wall FFT bandpass.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: PV mode. Default `extract`.
  * `--lo-bin`: Lowest bin. Default `10`.
  * `--hi-bin`: Highest bin. Default `100`.
  * `--fft-size`: FFT size. Default `2048`.

* **Example usage:**
  ```bash
  af cdp pvoc input.wav output.wav --lo-bin 50 --hi-bin 200
  ```

### CDP Repitch (`cdp repitch`)
CDP repitch: repitches the audio by analyzing zero-crossing wavesets and resampling them.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Repitch mode. Default `quantize`.
  * `--target-hz`: Target frequency in Hz. Default `261.63`.

* **Example usage:**
  ```bash
  af cdp repitch input.wav output.wav --mode quantize --target-hz 440.0
  ```

### CDP Strange (`cdp strange`)
CDP strange: strange spectral operations like spectral inversion.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Strange mode. Default `invert`.
  * `--mix`: Dry/wet mix. Default `1.0`.
  * `--fft-size`: FFT size. Default `2048`.

* **Example usage:**
  ```bash
  af cdp strange input.wav output.wav --mix 0.8
  ```
### CDP Stretch (`cdp stretch`)
CDP stretch: stretches the audio in the time domain using granular synthesis.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Stretch mode. Default `time`.
  * `--stretch-factor`: Time stretch multiplier. Default `2.0`.
  * `--grain-size-ms`: Grain size in ms. Default `50.0`.

* **Example usage:**
  ```bash
  af cdp stretch input.wav output.wav --mode time --stretch-factor 1.5 --grain-size-ms 40.0
  ```
### Chebyshev Waveshaper (`chebyshev`)
Creates harmonic distortion by waveshaping the input signal using Chebyshev polynomials. It allows you to control the gain of individual harmonics.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-g, --harmonics`: Comma-separated dB values for the 1st, 2nd, 3rd, 4th, 5th, and 7th harmonics. Default is `0,-60,-60,-60,-60,-60` (only 1st harmonic active).
  * `--makeup`: Makeup gain in dB. Default is `0.0`.

* **Example usages:**
  * Shape a sound by adding significant 2nd and 3rd harmonics:
    ```bash
    af chebyshev input.wav output.wav --harmonics 0,-6,-12,-60,-60,-60
    ```

* **Potential Issues:**
  * Adding even harmonics (2nd, 4th, etc.) introduces a DC offset because even Chebyshev polynomials evaluate to non-zero values at zero. You may want to highpass filter the output if it causes headroom issues.

---

### Clouds Diffuser (`clouds-diffuser`)
A series cascade of prime-scaled all-pass filters designed to smear sharp transients, transforming clicks and drums into soft ambient pad sounds.

* **Command Syntax:**
  ```bash
  af clouds-diffuser input.wav output.wav [options]
  ```
* **Parameters:**
  * `--size`: Number of all-pass stages in series (`1` to `8`, default `4`).
  * `--coefficient`: All-pass filter reflection feedback coefficient (default `0.5`, supports envelopes).
  * `--delay-ms`: Base delay time in milliseconds for the first diffuser stage (default `10.0`, supports envelopes).

---

### Clouds Reverb (`clouds-reverb`)
A port of the Dattorro plate-class feedback delay network (FDN) diffuser reverb. Sums input signals, smears transients through a cascade of 4 input all-pass filters, and injects them into a modulated loop tank with damping and cross-feedback to produce a signature lush spatial wash.

* **Command Syntax:**
  ```bash
  af clouds-reverb input.wav output.wav [options]
  ```
* **Parameters:**
  * `--room-size`: Feedback loop decay rate (`0.0` to `1.0`, default `0.5`, supports envelopes).
  * `--damping`: High frequency damping/absorption coefficient (`0.0` to `1.0`, default `0.5`, supports envelopes).
  * `--diffusion`: Input/tank all-pass filter coefficient (`0.0` to `1.0`, default `0.625`, supports envelopes).
  * `--lfo-rate`: LFO frequency sweep speed multiplier (default `1.0`).
  * `--wet-dry`: Balance between dry/wet signals (`0.0` to `1.0`, default `0.5`).

---

### Comb Splitter (`mammut-combsplit`)
Splits the FFT spectrum of the input file into multiple files using a comb filter pattern, and resynthesizes each to a separate file (e.g. `input-0.wav`, `input-1.wav`, ...).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `-b, --block-size`: Comb filter block size in bins. Default is `99`.
  * `-n, --num-files`: Number of split output files to generate. Default is `10`.

* **Example usage:**
  * Split a file into 4 comb-filtered files with a block size of 50:
    ```bash
    af mammut-combsplit input.wav --block-size 50 --num-files 4
    ```

---

### Compressor (`compressor`)
A dynamic range compressor ported from Emmet Hayes' JUCE compressor. Features soft/hard knee curves, threshold, ratio, attack, release, and makeup gain with peak envelope detection.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--threshold`: Threshold level in dB `[-60.0, 0.0]`. Default `-20.0`.
  * `--ratio`: Compression slope ratio `[1.0, 20.0]`. Default `4.0`.
  * `--attack-ms`: Attack time in milliseconds `[0.1, 100.0]`. Default `20.0`.
  * `--release-ms`: Release time in milliseconds `[10.0, 1000.0]`. Default `100.0`.
  * `--knee-width`: Soft-knee range width in dB `[0.0, 20.0]`. Default `6.0`.
  * `--makeup`: Output makeup gain boost in dB `[0.0, 24.0]`. Default `0.0`.
  * `--normalize`: Peak-normalize output to 0 dB.

* **Example usage:**
  ```bash
  af compressor input.wav output.wav --threshold -18.0 --ratio 3.0 --attack-ms 10.0 --release-ms 120.0
  ```

---

### Crusher (`crusher`)
Crusher effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--normfreq`: Normfreq or shape:val envelope. Default `0.1`.
  * `--bits`: Bits or shape:val envelope. Default `8.0`.

* **Example usage:**
  ```bash
  af crusher input.wav output.wav
  ```
### Decimator / Bitcrusher (`decimate`)
Reduces sample rate (sample-and-hold block averaging) and bit depth (using continuous fractional masking).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-d, --depth`: Target bit depth (float between `1.0` and `24.0`). Default is `16.0`.
  * `-f, --folds`: Downsampling folds factor (exponent `0.0` to `8.0`, averaging block size is `2**folds`). Default is `0.0`.

* **Example usages:**
  * Reduce bit depth to 8.5 bits and decimate sample rate by a factor of 8 ($2^3$):
    ```bash
    af decimate input.wav output.wav --depth 8.5 --folds 3.0
    ```

* **Potential Issues:**
  * Extreme downsampling and bit crushing will introduce high-frequency aliasing and noise. Keep output levels under control as digital noise can be harsh.

---

### Dynamics Compander (`compand`)
A time-domain dynamics processor (compressor / expander / gate) with RMS or peak detection and soft-knee.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-r, --ratio`: Compression ratio (float between `0.01` and `10.0`). Default is `1.0`.
  * `-t, --threshold`: Threshold in dB. Default is `-40.0` dB.
  * `-a, --attack`: Attack time in ms (1.0 to 100.0). Default is `20.0` ms.
  * `-s, --release`: Release time in ms (100.0 to 2000.0). Default is `500.0` ms.
  * `--knee`: Soft knee width (0.0 to 1.0). Default is `0.0` (hard knee).
  * `--makeup`: Makeup gain in dB. Default is `0.0` dB.
  * `--detect`: Level detection mode (`peak`, `rms`). Default is `peak`.

* **Example usages:**
  * Apply soft-knee RMS compression with a ratio of 0.4:
    ```bash
    af compand input.wav output.wav --ratio 0.4 --threshold -24.0 --knee 0.5 --detect rms --makeup 4.0
    ```

* **Potential Issues:**
  * High makeup gain or extremely low thresholds can significantly boost noise floors. Fast attack times can cause transient distortion in peak mode.

---

### FDN Reverb (`fdn_reverb`)
A 12-channel Feedback Delay Network (FDN) algorithmic reverb engine, ported from Radosław's prototype. It uses prime-spaced delay lines, an orthogonal circulant feedback mixing matrix to ensure dense colorless reflections, first-order damping lowpass filters, and an output tonal correction filter.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--t60`: Reverb decay time (in seconds) for the late field to decay 60 dB. Default `1.5`.
  * `--damping`: High-frequency loop damping parameter `[0.01, 0.99]`. Default `0.4`.
  * `--wet-dry`: Wet/dry mix balance `[0.0, 1.0]`. Default `0.5`.
  * `--normalize`: Peak-normalize output to 0 dB.

* **Example usage:**
  ```bash
  af fdn-reverb input.wav output.wav --t60 2.5 --damping 0.35
  ```

---

### Feed-Forward Delay (`feedforward`)
A pure feed-forward comb filter/delay effect. This natively vectorized NumPy implementation loads the entire buffer into memory, calculating the delay instantaneously without fractional interpolation or feedback loops, making it extremely fast.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--delay-ms`: The delay time in milliseconds (supports envelopes). Default `10.0`.
  * `--wet-dry`: The wet/dry mix ratio from 0.0 to 1.0 (supports envelopes). Default `0.5`.
  * `--normalize`: Peak-normalize output to 0 dB (flag).

* **Example usages:**
  * Create a classic slapback echo:
    ```bash
    af feedforward input.wav output.wav --delay-ms 80.0 --wet-dry 0.5
    ```
  * Create a flanging effect using a sine envelope for delay time:
    ```bash
    af feedforward input.wav output.wav --delay-ms "sine:5.0"
    ```

---

### Fractional Calculus Compressor (`fractional-calculus-compressor`)
OUTPUT_PATH Fractional Calculus Compressor effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--threshold TEXT  Threshold or shape:val envelope`
  * `--ratio TEXT      Ratio or shape:val envelope`
  * `--alpha TEXT      Alpha or shape:val envelope`
  * `--attack TEXT     Attack or shape:val envelope`
  * `--release TEXT    Release or shape:val envelope`
  * `--glow TEXT       Glow or shape:val envelope`

* **Example usage:**
  ```bash
  af fractional-calculus-compressor input.wav output.wav
  ```

### Fracture File (`fracture`)
Splits an audio file into multiple uniquely named padded outputs based on a fixed or time-varying length (using parameter envelopes) or an audio silence threshold.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the base output audio file. Individual chunks will be appended with an underscore and a padded index (e.g. `out_01.wav` to `out_12.wav`).
  * `--split-by`: Split mode. Choices: `length`, `threshold`, `vad`. Default is `length`.
  * `--length`: Chunk length in milliseconds, a percentage of the total duration (implicitly when value <= 100.0, or explicitly ending with `%` like `0.1%`), or a `shape:val` envelope string. Default is `1000.0`.
  * `--threshold`: Silence threshold in dB (files will be split when the audio level drops below this threshold) or VAD sensitivity threshold in dB. Default is `-40.0`.
  * `--start`: Start time in seconds to pre-trim the audio before fracturing. Default is `0.0`.
  * `--duration`: Duration in seconds to pre-trim the audio before fracturing. Optional.

* **Example usages:**
  * Split an audio file into chunks of decreasing size (from 1000ms down to 0ms) using a linear fall envelope:
    ```bash
    af fracture input.wav output.wav --split-by length --length linear_fall:1000.0
    ```
  * Split an audio file into 1000 equal chunks (each 0.1% of the total length):
    ```bash
    af fracture input.wav output.wav --split-by length --length 0.1
    ```
  * Split an audio file by silence threshold:
    ```bash
    af fracture voice.wav phrase.wav --split-by threshold --threshold -35.0
    ```

---

### Frequency Splicer (`frequency-splicer`)
Frequency Splicer effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--interval-type TEXT  Interval Type`
  * `--base-freq TEXT      Base Freq or shape:val envelope`

* **Example usage:**
  ```bash
  af frequency-splicer input.wav output.wav
  ```

### Glitch (`glitch`)
Glitch effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--n-segments TEXT   N Segments or shape:val envelope`
  * `--intensity TEXT    Intensity or shape:val envelope`
  * `--loop-length TEXT  Loop Length or shape:val envelope`

* **Example usage:**
  ```bash
  af glitch input.wav output.wav
  ```

### Granular Delay / Bubbler (`bubbler`)
A dense granular delay running up to 8 voices with randomized delay times, pitch transpositions, and playback direction reversal.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-t, --time`: Base delay time in ms. Default is `500.0` ms.
  * `-d, --density`: Grain density (0.0 to 1.0). Default is `0.8`.
  * `--grain-size`: Grain size relative to delay time (0.0 to 1.0). Default is `0.2`.
  * `--grain-size-var`: Grain size variation (0.0 to 1.0). Default is `0.0`.
  * `--grain-start-var`: Grain start variation (0.0 to 1.0). Default is `0.0`.
  * `--time-var`: Time variation (0.0 to 1.0). Default is `0.0`.
  * `--reversal`: Grain reversal probability (0.0 to 1.0). Default is `0.0`.
  * `--pitch-shift`: Transposition factor in semitones. Default is `0.0`.
  * `--pitch-var`: Transposition variation in semitones. Default is `0.0`.
  * `-f, --feedback`: Feedback percentage. Default is `0.0`%.
  * `--filter-freq`: Feedback filter cutoff in Hz. Default is `20000.0`.
  * `--resonance`: Feedback filter resonance percentage. Default is `50.0`%.

* **Example usages:**
  * Generate a dense reverse-transposed cloud of grains:
    ```bash
    af bubbler input.wav output.wav --time 600.0 --density 1.2 --reversal 0.5 --pitch-shift 12.0 --pitch-var 3.0 --feedback 30.0
    ```

* **Potential Issues:**
  * High grain density values will create CPU-heavy processing. Make sure not to set density excessively high on very long audio files.

---

### Granular Synthesis (`granular`)
Perform granular synthesis on the input audio. This breaks the audio down into micro-grains and reconstructs it, allowing independent control over time and pitch, as well as glitchy textures and ambient scattering.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--grain-length-ms`: The size of each audio grain in milliseconds (supports envelopes). Default `50.0`.
  * `--density`: Density of grains per second (supports envelopes). Default `20.0`.
  * `--jitter-ms`: Random variation in the playback position in milliseconds (supports envelopes). Default `0.0`.
  * `--position-distribution`: Distribution curve for jitter. Choices: `uniform`, `gaussian`. Default `uniform`.
  * `--pitch-range`: Random pitch shifting applied to grains in semitones (supports envelopes). Default `0.0`.
  * `--time-stretch`: Time stretch factor (1.0 = normal, 2.0 = half speed) (supports envelopes). Default `1.0`.
  * `--reverse-prob`: Probability (0.0 to 1.0) of reversing a grain (supports envelopes). Default `0.0`.
  * `--pan-spread`: Stereo width for panning the grains (0.0 to 1.0) (supports envelopes). Default `0.0`.
  * `--output-length-s`: Force the output audio length in seconds. If omitted, the length is estimated automatically based on the time-stretch envelope.
  * `--cross-correlation`: Enable zero-crossing alignment to reduce phase cancellation (flag).
  * `--normalize`: Peak-normalize output to 0 dB (flag).

* **Example usages:**
  * Create a texture with random jitter and panning:
    ```bash
    af granular input.wav ambient.wav --jitter-ms 200.0 --pan-spread 1.0
    ```
  * Slow down audio 4x without changing pitch:
    ```bash
    af granular input.wav slow.wav --time-stretch 4.0 --cross-correlation
    ```

---

### Image <-> Sound (`image2sound2image`)
Converts audio into a spectrogram image, or synthesizes audio from an image file using a zigzag diagonal spectral traversal.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input file (WAV for sound, PNG/JPG/BMP for image).
  * `OUTPUT_PATH`: Path to the output file (PNG for sound input, WAV for image input).
  * `-sr, --samplerate`: Output sample rate in Hz when converting image -> sound. Default is `44100`.

* **Example usages:**
  * Convert a sound file to a grayscale spectrogram image:
    ```bash
    af image2sound2image sound.wav spectrogram.png
    ```
  * Synthesize audio from a spectrogram image:
    ```bash
    af image2sound2image spectrogram.png sound_recon.wav --samplerate 44100
    ```

* **Potential Issues:**
  * Images must be single-channel grayscale or they will be converted to grayscale internally. High-resolution images can result in large output audio files.

---

### Independent Formant Shifter (`af cdp formants`)
Shifts spectral formants independently of pitch using cepstral liftering for envelope extraction.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-s, --shift`: Formant shift factor (e.g. `1.5` to shift formants up, `0.7` to shift down). Default is `1.0`.
  * `-l, --lifter`: Number of low cepstral coefficients to keep for envelope extraction. Default is `30`.
  * `-f, --fft-size`: FFT size. Default is `2048`.

* **Example usages:**
  * Shift formants up by 30% without changing the pitch:
    ```bash
    af cdp formants input.wav output.wav --shift 1.3
    ```

* **Potential Issues:**
  * Extremely low lifter coefficients (< 10) will capture too little envelope detail, leading to poor formant tracking.
  * Formant shifts greater than 2.0 or less than 0.5 can lead to synthetic-sounding spectral shapes.

---

### Lofi (`lofi`)
Lofi effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--drive TEXT                Drive or shape:val envelope`
  * `--quantize-q TEXT           Quantize Q or shape:val envelope`
  * `--reduced-sample-rate TEXT  Reduced Sample Rate or shape:val envelope`
  * `--kbps-rate TEXT            Kbps Rate or shape:val envelope`
  * `--mp3-iterations TEXT       Mp3 Iterations or shape:val envelope`

* **Example usage:**
  ```bash
  af lofi input.wav output.wav
  ```

### Melt Spectrum (`melt-spectrum`)
Melt Spectrum effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--slice-size TEXT  Slice Size or shape:val envelope`

* **Example usage:**
  ```bash
  af melt-spectrum input.wav output.wav
  ```

### Mid/Side Matrix Mixer (`matrix`)
Encodes Left/Right stereo into Mid/Side or decodes Mid/Side into Left/Right.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-d, --direction`: Direction: `lr2ms` (encode) or `ms2lr` (decode). Default is `lr2ms`.
  * `--mid-gain`: Mid gain in dB. Default is `0.0`.
  * `--side-gain`: Side gain in dB. Default is `0.0`.

* **Example usages:**
  * Encode a stereo file to Mid/Side, boosting the side channel by +3dB:
    ```bash
    af matrix stereo_input.wav ms_output.wav --direction lr2ms --side-gain 3.0
    ```

* **Potential Issues:**
  * Input files will be treated as stereo. If a mono input is supplied, it is automatically duplicated to stereo first.

---
### Modulated Feedback Delay (`delay`)
A feedback delay line featuring LFO modulation, input envelope modulation, dual-head crossfading, lowpass filtering, and soft clipping.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-t, --time`: Base delay time in ms (1.0 to 5000.0). Default is `100.0` ms.
  * `-f, --feedback`: Feedback percentage (0.0% to 200.0%). Default is `50.0`%.
  * `--feedback-invert`: Inverts feedback phase.
  * `--mod-speed`: LFO speed in Hz (0.01 to 10.0). Default is `0.2` Hz.
  * `--mod-depth`: LFO modulation depth (0.0% to 100.0%). Default is `0.0`%.
  * `--mod-shape`: LFO shape (`sine`, `triangle`, `square`, `rampup`, `rampdown`, `random`). Default is `sine`.
  * `--env-mod`: Envelope modulation depth (0.0 to 1.0) applied to delay time. Default is `0.0`.
  * `--filter-freq`: Feedback filter cutoff in Hz. Default is `20000.0` (bypassed).
  * `--resonance`: Feedback filter resonance percentage. Default is `50.0`%.
  * `--heads`: Number of read heads (`1` or `2`). Default is `1`.
  * `--freeze`: Enable infinite loop mode.

* **Example usages:**
  * Create a modulated delay with a triangle LFO and 2-head crossfading:
    ```bash
    af delay input.wav output.wav --time 300.0 --feedback 60.0 --mod-depth 15.0 --mod-shape triangle --heads 2
    ```

* **Potential Issues:**
  * High feedback values (>100%) can lead to self-oscillation and runaway gain. The feedback path uses an arctan clipper to keep output level bounded, but clipping distortion will occur.

---

### Mono2Stereo (`mono2stereo`)
Converts a mono audio file to a stereo file by duplicating the single channel into both left and right channels.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the mono input audio file.
  * `OUTPUT_PATH`: Path to the stereo output audio file.

* **Example usages:**
  * Duplicate mono to stereo:
    ```bash
    af mono2stereo mono.wav stereo.wav
    ```

---

### Moog Ladder Filter (`moog_ladder`)
A 4-pole 24 dB/octave resonant lowpass filter implemented as five selectable circuit models of the classic
Moog transistor ladder. Envelope sweeps are supported for both cutoff frequency and resonance, making
filter sweeps a first-class feature.

**Model licence summary:**

| Model | Original author | Licence |
|---|---|---|
| `krajeski` (default) | Aaron Krajeski, 2018 | Unlicense (public domain) |
| `stilson` | Tim Stilson / David Lowenfels | Unlicense (public domain) |
| `musicdsp` | Anonymous, musicdsp.org | CC-BY-SA (suggested) |
| `improved` | Stefano D'Angelo & Vesa Välimäki | ISC |
| `huovilainen` | Antti Huovilainen / Victor Lazzarini (CSound5) | LGPLv2.1 |

All five C++ reference implementations were collected by ddiakopoulos at
<https://github.com/ddiakopoulos/MoogLadders> (repository: Unlicense).

> **LGPLv2.1 note (huovilainen model):** The `huovilainen` implementation is derived from CSound5
> (LGPLv2.1). If you redistribute a closed-source binary that incorporates this model you must
> dynamically-link the relevant code or provide the object files so users can relink against a
> modified version. For open-source or personal use there are no restrictions.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--cutoff`: Cutoff frequency in Hz or envelope (`shape:value`). Default `1000.0`.
  * `--resonance`: Resonance 0.0 – 1.0 or envelope. Values ≥ 1.0 can self-oscillate on `huovilainen` and `improved`. Default `0.1`.
  * `--model`: Circuit topology. Choices: `krajeski`, `huovilainen`, `stilson`, `musicdsp`, `improved`. Default `krajeski`.
  * `--drive`: Input gain multiplier. Higher values saturate the nonlinearities harder. Default `1.0`.
  * `--normalize` / `--no-normalize`: Peak-normalise output to 0 dB. Default off.

* **Example usages:**
  * Classic lowpass resonant sweep (linear rise from 200 Hz to 8000 Hz):
    ```bash
    af moog-ladder input.wav output.wav --cutoff "linear_rise:8000" --resonance 0.6
    ```
  * Self-oscillating Huovilainen model at full resonance:
    ```bash
    af moog-ladder input.wav output.wav --model huovilainen --resonance 1.1 --cutoff 400
    ```
  * Heavy transistor saturation with Krajeski model:
    ```bash
    af moog-ladder input.wav output.wav --drive 4.0 --cutoff 600 --resonance 0.4
    ```

* **Potential Issues:**
  * Very high resonance (≥ 1.0) with the `improved` or `huovilainen` models can produce
    sustained self-oscillation tones or DC offset. Use `--normalize` to tame the output.
  * The `musicdsp` model clips at high resonance due to a cubic limiter; this is intentional.
  * Python per-sample loops make this filter noticeably slower than vectorised SoX effects.
    For long files, processing may take several seconds per minute of audio.

---

### Moorer Reverb (`moorer_reverb`)
James A. Moorer's classic 1979 resonant algorithmic plate/room reverb, ported from Radosław's prototype. It models the early reflections using a tapped delay line with 6 taps, followed by a late reverb network featuring 6 parallel comb filters with first-order lowpass filters in their feedback loops for damping, and a series output all-pass filter.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--room-size`: Decay rate/gain coefficient of the comb filter feedback loops `[0.1, 0.99]`. Default `0.8`.
  * `--damping`: Damping coefficient representing wall absorption and high-frequency decay `[0.0, 0.8]`. Default `0.3`.
  * `--wet-dry`: Wet/dry mix balance `[0.0, 1.0]`. Default `0.5`.
  * `--width`: Stereo width scaling factor `[0.0, 2.0]`. Default `1.0`.
  * `--normalize`: Peak-normalize output to 0 dB.

* **Example usage:**
  ```bash
  af moorer-reverb input.wav output.wav --room-size 0.85 --damping 0.4 --wet-dry 0.6
  ```

---

### Multiband Distortion (`multiband_distortion`)
A multiband saturation effect ported from Emmet Hayes' distortion plugin. It splits the incoming audio into Low, Mid, and High frequency bands using Butterworth crossover filters, shapes them with independent drive levels, and recombines the bands.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--freq1`: Low-to-Mid crossover split frequency in Hz. Default `150.0`.
  * `--freq2`: Mid-to-High crossover split frequency in Hz. Default `2500.0`.
  * `--drive-low`: Saturation drive multiplier for Low band. Default `1.0`.
  * `--drive-mid`: Saturation drive multiplier for Mid band. Default `1.0`.
  * `--drive-high`: Saturation drive multiplier for High band. Default `1.0`.
  * `--wet-dry`: Wet/dry mix balance `[0.0, 1.0]`. Default `0.5`.
  * `--normalize`: Peak-normalize output to 0 dB.

* **Example usage:**
  ```bash
  af multiband-distortion input.wav output.wav --freq1 200 --freq2 3000 --drive-mid 3.0 --drive-high 2.0
  ```

---

### Multiply (`mammut-multiply`)
Performs cross-synthesis of two audio files using full-file global FFT operations.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the first input audio file.
  * `MULTIPLY_PATH`: Path to the second input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-m, --mode`: Choice of cross-synthesis modes:
    * `convolve`: Complex spectrum multiplication.
    * `correlate`: Multiplication with conjugate of the second sound.
    * `fun`: Custom complex cross-modulation.
    * `a_b`: Raises amplitude of first sound to the power of amplitude of the second sound.
    * `phase_amp`: Combines magnitude of first sound with phase of the second sound.

* **Example usage:**
  * Cross-synthesize two sounds by taking the amplitude of the first and phase of the second:
    ```bash
    af mammut-multiply sound1.wav sound2.wav output.wav -m phase_amp
    ```

---

### Negative Audio (`negative-audio`)
Negative Audio effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--threshold TEXT   Threshold or shape:val envelope`
  * `--ratio TEXT       Ratio or shape:val envelope`
  * `--attack-ms TEXT   Attack Ms or shape:val envelope`
  * `--release-ms TEXT  Release Ms or shape:val envelope`

* **Example usage:**
  ```bash
  af negative-audio input.wav output.wav
  ```

### Offline Texture Generator (`af cdp texture`)
Generates a dense sonic cloud by scattering, layering, and panning grains from the source file.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-d, --density`: Number of grains generated per second. Default is `20.0`.
  * `-g, --grain-dur`: Average grain duration in seconds. Default is `0.1`.
  * `--dur`: Total output duration in seconds. Default is `5.0`.
  * `-s, --pitch-shift`: Average pitch shift of grains in semitones. Default is `0.0`.
  * `--pitch-var`: Pitch shift random variation in semitones. Default is `0.0`.
  * `--pan-var`: Panning variation (0.0 to 1.0). Default is `0.5`.

* **Example usages:**
  * Generate a 5-second cloud of panned, pitched grains:
    ```bash
    af cdp texture input.wav output.wav --density 40.0 --grain-dur 0.15 --pitch-shift -12.0 --pitch-var 5.0
    ```

* **Potential Issues:**
  * High grain density values or very long output durations can consume more memory and take longer to compute.

---

### Paulstretch (`paulstretch`)
Perform extreme time stretching using Paul's Extreme Sound Stretch algorithm, designed for massive time stretching (e.g. 10x to 1000x or more). It randomizes the phase spectrum of overlapped windowed sections to prevent metallic "phasiness" and comb filtering.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-s, --stretch`: Stretch factor (e.g. `10.0` for 10x duration, `50.0` for 50x). Default is `8.0`.
  * `-w, --window-size`: Window size in seconds. Default is `0.25`.

* **Example usages:**
  * Stretch a sound file to 10x duration with a 0.25 second window:
    ```bash
    af paulstretch input.wav output_stretched.wav --stretch 10.0
    ```
  * Stretch a sound file to 50x duration with a larger 1.0 second window (better for smooth textures):
    ```bash
    af paulstretch input.wav output_stretched.wav --stretch 50.0 --window-size 1.0
    ```

* **Potential Issues:**
  * Because Paulstretch completely randomizes the phase, all transient sharpness is lost. It is not suitable for small stretch factors (< 2.0) where transient clarity is desired; use `pvoc` instead.
  * Extremely long window sizes with high stretch factors can require significant memory/CPU to calculate FFTs, though the implementation uses block-writing to keep memory usage bounded.

---

### Phase Vocoder (`pvoc`)
Performs time-stretching (using overlap-add resynthesis) and pitch-shifting (using additive oscillator bank resynthesis).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-s, --stretch`: Time-stretch factor (e.g. `2.0` doubles the duration, `0.5` halves it).
  * `-p, --shift`: Pitch-shift factor in semitones (e.g. `12.0` for an octave up, `-5.0` for a fourth down).
  * `-w, --window-type`: Window type to use. Choices: `hamming`, `vonhann`, `kaiser`, `ramp`, `rectangle`, `sinc`, `triangle`. Default is `hamming`.
  * `-f, --fft-size`: FFT size/points. Default is `1024`.
  * `-o, --overlap`: Overlap factor (overlap band ratio). Default is `4`.
  * `-l, --phase-locking`: Enable identity phase-locking to minimize phaseiness/smearing.
  * `--gate-thresh`: Spectral gate threshold level (dB). Default is `-100.0` (practically off).
  * `--gate-ratio`: Spectral gate masking ratio (relative to peak amplitude). Default is `0.0`.

* **Example usages:**
  * Slow down a sound file to 2.5x duration with phase locking:
    ```bash
    af pvoc input.wav output.wav --stretch 2.5 --phase-locking
    ```
  * Pitch-shift a sound file up by 7 semitones (perfect fifth) with a 2048 FFT size:
    ```bash
    af pvoc input.wav output.wav --shift 7.0 --fft-size 2048
    ```

* **Potential Issues:**
  * Large stretch factors (>4.0) without phase locking can sound "smeary" or reverberant.
  * Pitch-shifting large intervals can cause "formant shifting," making voices sound like chipmunks or giants.
  * Low FFT sizes (<512) will have poor frequency resolution, leading to metallic ring mod-like artifacts. Very high FFT sizes (>4096) will smear transients.

---

### Phase Vocoder Pitch Shifter (`pitchshift`)
Shifts the pitch of an audio file in semitones while preserving its duration, utilizing Phase Vocoder resynthesis. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-s, --shift`: Pitch shift in semitones (e.g. `12.0` for octave up, `-7.0` for fifth down) or `shape:val` envelope. Default is `0.0`.

* **Example usages:**
  * Pitch shift a vocal up using a sine wave vibrato envelope:
    ```bash
    af pitchshift input.wav output.wav --shift sine:2.0
    ```

---

### Pitch Drift (`pitch-drift`)
Pitch Drift effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--drift-depth TEXT  Drift Depth or shape:val envelope`
  * `--drift-rate TEXT   Drift Rate or shape:val envelope`

* **Example usage:**
  ```bash
  af pitch-drift input.wav output.wav
  ```

### Pitch Flutter (`pitch-flutter`)
Pitch Flutter effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--base-rate TEXT  Base Rate or shape:val envelope`
  * `--rate-diff TEXT  Rate Diff or shape:val envelope`
  * `--depth TEXT      Depth or shape:val envelope`

* **Example usage:**
  ```bash
  af pitch-flutter input.wav output.wav
  ```

### Pitch-Shifting Delay (`pitchdelay`)
A time-domain pitch shifter utilizing dual-tap crossfading delay lines.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-t, --time`: Delay base time in ms (10.0 to 1000.0). Default is `300.0` ms.
  * `-s, --shift`: Semitone pitch shift factor (e.g. `-12.0` for octave down, `5.0` for fourth up). Default is `0.0`.
  * `-f, --feedback`: Feedback percentage (0.0% to 200.0%). Default is `50.0`%.
  * `--loop-depth`: Loop window size percentage (10.0% to 100.0%). Default is `25.0`%.

* **Example usages:**
  * Shift a sound up by a perfect fourth (+5 semitones) with feedback:
    ```bash
    af pitchdelay input.wav output.wav --shift 5.0 --feedback 40.0
    ```

* **Potential Issues:**
  * Shifting pitch creates periodic phase discontinuities/glitches. Tweaking the base `--time` and `--loop-depth` can help align the crossfade size to the transient rate of your input material.

---

### Randomized Chunk Recombiner (`recombine`)
Slices the audio file into small chunks and shuffles them randomly. Supports seed-based reproducible shuffling and randomized chunk sizes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-c, --chunk-size`: Base chunk size in milliseconds. Default is `500.0` ms.
  * `--seed`: Random seed for reproducible chunk shuffling. Default is `None`.
  * `--randomize-size`: Randomize the duration of each individual chunk between 50% and 150% of the target `--chunk-size`.
  * `--size-seed`: Random seed for reproducible chunk size randomization. Default is `None`.

* **Example usages:**
  * Recombine a drum loop randomly with randomized chunk sizes:
    ```bash
    af recombine loop.wav scrambled.wav --chunk-size 250.0 --randomize-size --seed 42 --size-seed 99
    ```

---

### Real/Imag Splitter (`mammut-split-real-imag`)
Splits the FFT spectrum of the input file into Real-only (imaginary set to 0) and Imaginary-only (real set to 0) components, resynthesizing and saving two separate files.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.

---

### Resample (`resample`)
Resamples the audio file to a new target sample rate (using `scipy.signal.resample`) and/or converts its bit depth.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-sr, --target-sr`: Target sample rate in Hz. Default is `44100`.
  * `-bd, --bit-depth`: Target bit depth (choices: `8`, `16`, `24`, `32`). Default is `None` (keeps original bit depth).

* **Example usages:**
  * Resample a file to 22050 Hz and convert it to 16-bit depth:
    ```bash
    af resample input.wav output.wav --target-sr 22050 --bit-depth 16
    ```

* **Potential Issues:**
  * Resampling performs band-limited interpolation using Fast Fourier Transforms (FFT). While it preserves the original pitch and speed, resampling extremely large audio files can require significant memory and processing time.

---

### Ring Modulation (`ringmod`)
Multiplies an input audio file with a modulator file sample-by-sample, with optional smoothing windows.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `MODULATOR_PATH`: Path to the modulator audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-w, --window-type`: Smoothing window type applied to the modulation blocks. Default is `rectangle`.

* **Example usages:**
  * Ring modulate a vocal with a sine wave or synth modulator:
    ```bash
    af ringmod voice.wav synth_mod.wav robotic_voice.wav
    ```

* **Potential Issues:**
  * Modulating with high-amplitude signals can easily cause digital clipping if output normalization fails or is bypassed.
  * If the modulator file is shorter than the input, modulation stops at the end of the modulator file length.

---

### Sequential File Stitcher (`stitch`)
Concatenates two audio files together sequentially, with an optional crossfade transition between the two segments. Automatically handles sample rate, bit depth, and channel layout incompatibilities by upgrading/converting formats.

* **Command-line flags:**
  * `INPUT_PATH_A`: Path to the first audio file.
  * `INPUT_PATH_B`: Path to the second audio file.
  * `OUTPUT_PATH`: Path to the output stitched audio file.
  * `--target-sr`: Target sample rate in Hz (optional, defaults to the maximum rate of the two inputs).
  * `--bit-depth`: Target bit depth. Choices: `8`, `16`, `24`, `32` (optional, defaults to the maximum depth of the two inputs).
  * `--fade`: Crossfade duration in milliseconds. Defaults to `0.0` (no crossfade).
  * `--fade-type`: Fade transition shape. Choices: `triangular`, `cosine_2` (raised cosine / Hann window), `cosine_4` (constant power cosine). Defaults to `cosine_2`.

* **Example usages:**
  * Stitch two files, converting the result to 44100 Hz 16-bit PCM:
    ```bash
    af stitch intro.wav verse.wav full.wav --target-sr 44100 --bit-depth 16
    ```
  * Stitch two files with a 500ms constant power crossfade:
    ```bash
    af stitch intro.wav verse.wav full.wav --fade 500.0 --fade-type cosine_4
    ```

---

### SoX Allpass Filter (`sox-allpass`)
Applies a 2nd-order allpass filter to the audio file, passing all frequencies but modifying phase relations. Supports dynamic cutoff parameter sweeps.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frequency`: Center/cutoff frequency in Hz. Supports floats or envelopes. Default is `1000.0`.
  * `--q`: Resonance Q. Supports floats or envelopes. Default is `0.707`.

---

### SoX Bandpass Filter (`sox-bandpass`)
Applies a 2nd-order constant peak-gain bandpass filter, attenuating frequencies outside the passband. Supports dynamic cutoff sweeps.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frequency`: Center frequency in Hz. Supports floats or envelopes. Default is `1000.0`.
  * `--q`: Passband width Q. Supports floats or envelopes. Default is `0.707`.

---

### SoX Bandreject Notch Filter (`sox-bandreject`)
Applies a 2nd-order notch/bandreject filter, attenuating frequencies within the notch. Supports dynamic parameter sweeps.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frequency`: Notch center frequency in Hz. Supports floats or envelopes. Default is `1000.0`.
  * `--q`: Notch width Q. Supports floats or envelopes. Default is `0.707`.

---

### SoX Biquad Filter (`sox-biquad`)
Applies a 2nd-order IIR biquad filter with arbitrary user-specified coefficients.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--b0`, `--b1`, `--b2`: Numerator transfer function coefficients. Defaults are `1.0`, `0.0`, `0.0`.
  * `--a0`, `--a1`, `--a2`: Denominator transfer function coefficients. Defaults are `1.0`, `0.0`, `0.0`.

---

### SoX Cascading Echoes (`sox-echoes`)
Creates a series of cascading delay line echoes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gain-in`: Input gain level. Default is `0.6`.
  * `--gain-out`: Output gain level. Default is `0.4`.
  * `--delays`: Comma-separated list of delay times in ms. Default is `"200,400"`.
  * `--decays`: Comma-separated list of echo decays. Default is `"0.5,0.25"`.

---

### SoX CD De-emphasis Filter (`sox-deemph`)
Applies CD pre-emphasis playback de-emphasis equalization curve. Only supports inputs with sample rates of 44.1kHz or 48kHz.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.

---

### SoX Chorus (`sox-chorus`)
Lush 2-voice ensemble chorus delay.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--delay`: Base voice delay in ms. Default is `15.0`.
  * `--depth`: Sweep depth in ms. Default is `3.0`.
  * `--speed`: Sweep speed in Hz. Default is `0.5`.

---

### SoX Contrast Enhancement (`sox-contrast`)
Enhances or reduces dynamic contrast of the audio using a dynamic phase-modulation wave-shaper.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--contrast`: Contrast factor parameter between `0` and `100`. Default is `75.0`.

---

### SoX DC Offset Shift (`sox-dcshift`)
Applies a DC offset shift to the audio signal, with an optional peak limiter to prevent clipping.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--shift`: DC shift offset in normalized amplitude range `[-1.0, 1.0]`. Default is `0.0`.
  * `--limiter-gain`: Gain of the peak limiter to prevent saturation/clipping. Optional.

---

### SoX Echo (`sox-echo`)
Applies multiple feedforward echoes with discrete delays and decays.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gain-in`: Input gain scaler. Default is `0.6`.
  * `--gain-out`: Output mix gain scaler. Default is `0.4`.
  * `--delays`: Comma-separated delay times in ms. Default is `"200,400"`.
  * `--decays`: Comma-separated tap decay factors. Default is `"0.5,0.25"`.

---

### SoX Equalizer (`sox-equalizer`)
Applies a 2nd-order peaking equalizer filter to the audio file. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frequency`: Center frequency in Hz. Supports floats or envelopes. Default is `1000.0`.
  * `--q`: Bandwidth Q. Default is `1.0`.
  * `--gain`: Peak gain in dB. Supports floats or envelopes. Default is `0.0`.

---

### SoX Fade (`sox-fade`)
Applies a fade-in and/or fade-out curve to the audio.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--fade-in`: Fade-in duration in seconds. Default is `0.0`.
  * `--fade-out`: Fade-out duration in seconds. Default is `0.0`.
  * `--fade-type`: Fade curve type. Choices: `linear`, `cosine`. Default is `linear`.

---

### SoX Flanger (`sox-flanger`)
Modulated feedback delay flanging effect.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--delay`: Base delay in ms. Default is `2.0`.
  * `--depth`: Mod sweep depth in ms. Default is `2.0`.
  * `--speed`: Sweep LFO rate in Hz. Default is `0.5`.
  * `--feedback`: Feedback percentage. Default is `50.0`.

---

### SoX High-Shelf Treble Filter (`sox-treble`)
Applies a 2nd-order high-shelf filter to boost or cut treble frequencies. Supports dynamic parameter sweeps.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gain`: High shelf gain in dB. Default is `0.0`.
  * `--frequency`: Cutoff frequency in Hz. Default is `3000.0`.
  * `--q`: Shelf slope Q. Default is `0.5`.

---

### SoX Highpass Filter (`sox-highpass`)
Applies a 2nd-order highpass filter to the audio file, attenuating frequencies below the cutoff frequency. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frequency`: Cutoff frequency in Hz. Supports floats or `shape:val` envelopes. Default is `1000.0`.
  * `--q`: Resonance Q. Default is `0.707`.

---

### SoX Hilbert Transform (`sox-hilbert`)
Applies a 90-degree phase shift Hilbert transform.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.

---

### SoX Low-Shelf Bass Filter (`sox-bass`)
Applies a 2nd-order low-shelf filter to boost or cut bass frequencies. Supports dynamic parameter sweeps.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gain`: Low shelf gain in dB. Default is `0.0`.
  * `--frequency`: Cutoff frequency in Hz. Default is `100.0`.
  * `--q`: Shelf slope Q. Default is `0.5`.

---

### SoX Lowpass Filter (`sox-lowpass`)
Applies a 2nd-order lowpass filter to the audio file, attenuating frequencies above the cutoff frequency. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frequency`: Cutoff frequency in Hz. Supports floats or `shape:val` envelopes. Default is `1000.0`.
  * `--q`: Filter resonance/width Q. Supports floats or `shape:val` envelopes. Default is `0.707` (Butterworth).

* **Example usages:**
  * Lowpass filter with static 1500Hz cutoff:
    ```bash
    af sox-lowpass input.wav output.wav --frequency 1500.0
    ```
  * Sweep the cutoff frequency from 8000Hz down to 200Hz:
    ```bash
    af sox-lowpass input.wav output.wav --frequency linear_fall:8000.0 --q 1.0
    ```

---

### SoX Multiband Compander (`sox-mcompand`)
A 3-band multiband compander dynamics processor using Butterworth crossover filters.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--crossover1`: Low-to-mid crossover frequency in Hz. Default is `150.0`.
  * `--crossover2`: Mid-to-high crossover frequency in Hz. Default is `3000.0`.
  * `--low-ratio`: Low band compand ratio. Default is `1.0`.
  * `--low-thresh`: Low band compand threshold in dB. Default is `-40.0`.
  * `--mid-ratio`: Mid band compand ratio. Default is `1.0`.
  * `--mid-thresh`: Mid band compand threshold in dB. Default is `-40.0`.
  * `--high-ratio`: High band compand ratio. Default is `1.0`.
  * `--high-thresh`: High band compand threshold in dB. Default is `-40.0`.

---

### SoX Noise Profiler (`sox-noiseprof`)
Computes the mean magnitude spectrum of a noise-only segment of audio and writes it to a JSON profile file.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file containing noise.
  * `PROFILE_PATH`: Path to save the output JSON noise profile.

---

### SoX Noise Reduction (`sox-noisered`)
Reduces noise in an audio file using spectral subtraction based on a pre-calculated noise profile.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the noisy input audio file.
  * `PROFILE_PATH`: Path to the JSON noise profile file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--amount`: Noise reduction subtraction amount (0.0 to 1.0). Default is `0.5`.

---

### SoX OOPS (`sox-oops`)
Out-of-Phase Stereo effect. Subtracts the right channel from the left channel to cancel center-panned signals (like vocals or lead instruments).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the stereo input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.

---

### SoX Overdrive (`sox-overdrive`)
Applies soft-clipping overdrive distortion to the audio file. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gain`: Drive gain boost in dB. Default is `20.0`.
  * `--colour`: Asymmetry/colour factor. Default is `20.0`.

---

### SoX Pad (`sox-pad`)
Prepends and/or appends silence to an audio file.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--start`: Silence duration to prepend in seconds. Default is `0.0`.
  * `--end`: Silence duration to append in seconds. Default is `0.0`.

---

### SoX Phaser (`sox-phaser`)
Multi-stage allpass filter sweep phaser.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--speed`: Sweep LFO rate in Hz. Default is `0.5`.
  * `--f-min`: Minimum sweep frequency in Hz. Default is `100.0`.
  * `--f-max`: Maximum sweep frequency in Hz. Default is `2000.0`.
  * `--feedback`: Feedback percentage. Default is `50.0`.

---

### SoX Repeat (`sox-repeat`)
Repeats the entire audio file multiple times.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--count`: Number of repetitions (plays count + 1 times total). Default is `1`.

---

### SoX Reverb (`sox-reverb`)
Freeverb-based room reverberation simulator.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--room-size`: Room size factor (0.0 to 1.0). Default is `0.5`.
  * `--wet-gain`: Mix level of reverberated signal. Default is `0.33`.
  * `--dry-gain`: Mix level of original dry signal. Default is `0.5`.

---

### SoX RIAA Equalization Filter (`sox-riaa`)
Applies RIAA vinyl record playback equalization curve. Only supports inputs with sample rates of 44.1kHz, 48kHz, 88.2kHz, 96kHz, or 192kHz.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.

---

### SoX Silence Trim (`sox-silence`)
Trims leading and trailing silence/quiet segments from the audio file based on an RMS threshold.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--threshold`: Silence threshold in dB. Default is `-50.0`.
  * `--silence-sec`: Analysis frame size in seconds. Default is `0.1`.

---

### SoX Sinc Filter (`sox-sinc`)
Applies a windowed-sinc bandpass, lowpass, or highpass FIR filter.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--cutoff-l`: Lower cutoff frequency in Hz (for lowpass or bandpass). Optional.
  * `--cutoff-h`: Upper cutoff frequency in Hz (for highpass or bandpass). Optional.
  * `--taps`: FIR filter taps length. Default is `127`.

---

### SoX Speed (`sox-speed`)
Adjusts speed and pitch together by resampling the audio (varispeed).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--factor`: Varispeed multiplier factor. Default is `1.0`.

---

### SoX Tremolo (`sox-tremolo`)
Applies low-frequency amplitude modulation to the audio file. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--speed`: LFO frequency in Hz. Default is `5.0`.
  * `--depth`: Modulation depth percent (0.0 to 100.0). Default is `40.0`.

---

### SoX Trim (`sox-trim`)
Crops the audio file to a specified start time and duration.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--start`: Crop start time in seconds. Default is `0.0`.
  * `--duration`: Crop duration in seconds. Optional.

---

### Spectral Blurring (`af cdp blur`)
Averages spectral magnitudes over time to smear spectral clarity, creating smooth washes or smearing effects.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-b, --blur`: Blur factor between `0.0` (no blur) and `1.0` (infinite smear). Default is `0.95`.
  * `-f, --fft-size`: FFT window size. Default is `1024`.
  * `-o, --overlap`: Overlap factor. Default is `4`.

* **Example usages:**
  * Apply heavy spectral blurring (smear):
    ```bash
    af cdp blur input.wav output.wav --blur 0.98 --fft-size 2048
    ```

* **Potential Issues:**
  * Higher blur factors (e.g., > 0.98) can cause high latency and long wash decays, resembling large room reverbs.
  * Low FFT sizes will create metallic ring-modulation sounds, while very high FFT sizes can lose temporal accuracy.

---

### Spectral Combiner (`af cdp combine`)
Combines spectral data from two audio files bin-by-bin.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the first audio file.
  * `TARGET_PATH`: Path to the second audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-m, --mode`: Combine mode. Choices: `max` (keeps loudest bins), `min` (keeps quietest bins), `interleave` (alternates bins), `multiply` (cross-synthesis). Default is `max`.
  * `-f, --fft-size`: FFT size. Default is `1024`.

* **Example usages:**
  * Interleave spectral bins between input.wav and target.wav:
    ```bash
    af cdp combine input.wav target.wav output.wav --mode interleave
    ```

* **Potential Issues:**
  * Requires files to have comparable sample rates.
  * Multiply mode can result in very quiet output if the signals do not share spectral content, so normalization might be needed.

---

### Spectral Convolution (`convolve`)
Convolves an input file with a filter impulse response in the spectral domain using block overlap-add FFT.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `FILTER_PATH`: Path to the filter/impulse sound file (can be dummy value if `--knots` is specified).
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-w, --window-type`: Window function applied to the filter impulse response. Default is `rectangle`.
  * `-b, --brighten`: Applies a +6dB/octave high-pass filter to the impulse response spectrum.
  * `--normalize / --no-normalize`: Normalize output. Default is `--normalize`.
  * `--knots`: Dynamic spline FIR design knots specification (e.g. `'20:-10,1000:0,20000:6'` or path to knots file). Optional.
  * `--num-taps`: Number of taps to generate for knots-based filter. Default is `2047`.

* **Example usages:**
  * Convolve a file with a hall reverb impulse response:
    ```bash
    af convolve dry_input.wav reverb_ir.wav wet_output.wav
    ```
  * Convolve with brightening enabled and a Hamming window on the impulse response:
    ```bash
    af convolve input.wav ir.wav output.wav -w hamming --brighten
    ```

* **Potential Issues:**
  * If the filter file has a different sample rate than the input file, frequency shifts will occur. Ensure both files share the same sample rate.
  * Reverb tails or convolved tails are truncated at the end of the input file length.

---

### Spectral Dynamics (`dynamics`)
Performs per-bin spectral dynamics processing (spectral gating, compression, or expansion).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-t, --type`: Dynamics process type. Choices: `gate`, `expand`, `compress`. Default is `gate`.
  * `--threshold`: Threshold level in dB. Default is `-40.0`.
  * `-f, --factor`: Reduction factor (dB for gate, e.g. `0.01` or compress/expand ratios). Default is `0.01`.
  * `--low-band`: Lower frequency bin boundary. Default is `0`.
  * `--high-band`: Upper frequency bin boundary. Default is the Nyquist bin.
  * `--average`: Use 4-frame averaging for smoother trigger detection.
  * `--group`: Average gain factors per 1/3 octave bands (classic grouping).
  * `--relative`: Threshold relative to the peak bin amplitude of the frame.
  * `--trigger-file`: Path to an external trigger file to gate/compress input.

* **Example usages:**
  * Spectrally gate background noise below -45dB:
    ```bash
    af dynamics noisy.wav gated.wav --type gate --threshold -45.0 --factor 0.05
    ```
  * Spectrally compress peaks relative to the frame peak:
    ```bash
    af dynamics input.wav compressed.wav --type compress --threshold -12.0 --factor 0.5 --relative
    ```

* **Potential Issues:**
  * Gating with extremely fast attack/release without averaging can cause "spectral bubbling" or chirping artifacts. Enable `--average` to smooth out transitions.
  * Grouping (`--group`) averages gain factors across 1/3 octave bands, which reduces surgical precision but sounds much more natural for full-mix dynamics.

---
### Spectral Flow Compressor (`spectral-flow-compressor`)
Spectral Flow Compressor effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--threshold TEXT    Threshold or shape:val envelope`
  * `--ratio TEXT        Ratio or shape:val envelope`
  * `--viscosity TEXT    Viscosity or shape:val envelope`
  * `--window-size TEXT  Window Size or shape:val envelope`
  * `--hop-size TEXT     Hop Size or shape:val envelope`

* **Example usage:**
  ```bash
  af spectral-flow-compressor input.wav output.wav
  ```

### Spectral Morphing Filter (`morphfilter`)
Interpolates between two frequency-domain filter curves and filters the input signal using FFT overlap-add.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--filter1-file`: Path to a text file containing space- or comma-separated dB values representing the first filter shape. Default is flat 0dB.
  * `--filter2-file`: Path to a text file containing the second filter shape. Default is flat 0dB.
  * `-m, --morph`: Morph index between `0.0` (Filter 1) and `1.0` (Filter 2). Default is `0.5`.
  * `--depth`: Filter scale factor (0.0 to 1.0). Default is `1.0`.
  * `--tilt`: Tilt in dB applied to the spectrum. Default is `0.0`.
  * `-f, --fft-size`: FFT size. Default is `1024`.

* **Example usages:**
  * Morph between two filter response curves:
    ```bash
    af morphfilter input.wav output.wav --filter1-file lowpass.txt --filter2-file highpass.txt --morph 0.7 --tilt 1.5
    ```

* **Potential Issues:**
  * Bins are interpolated using linear interpolation, which is smooth but requires the text files to contain valid floating-point numbers. Ensure files are formatted correctly.

---

### Spectral Mutation (`mutate`)
Morphs/mutates between a source and a target sound file in the spectral domain.

* **Command-line flags:**
  * `SOURCE_PATH`: Path to the source audio file.
  * `TARGET_PATH`: Path to the target audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-t, --type`: Mutation algorithm type. Choices: `isim`, `lcm`, `iuim`, `usim`, `uuim`, `lcmiuim`, `lcmuuim`. Default is `usim`.
  * `-o, --omega`: Morph index between `0.0` (pure source) and `1.0` (pure target). Default is `0.5`.
  * `-p, --persistence`: Persistence index for random mutation tables (`0.0` to `1.0`). Default is `0.9`.
  * `-e, --emphasis`: Delta emphasis factor (`-1.0` to `1.0`). Default is `0.0`.
  * `--absolute`: Enable absolute threshold comparison instead of delta tracking.
  * `--sav`: Source absolute threshold value (dB). Default is `-40.0`.
  * `--tav`: Target absolute threshold value (dB). Default is `-40.0`.

* **Example usages:**
  * Perform a simple uniform morph (omega = 0.5) between a synth pad and a vocal track:
    ```bash
    af mutate pad.wav vocals.wav output.wav --type usim --omega 0.5
    ```
  * Perform linear contour mutation with high persistence:
    ```bash
    af mutate pad.wav vocals.wav output.wav --type lcm --persistence 0.95
    ```

* **Potential Issues:**
  * Mutation expects both files to have comparable frequency distributions. Morphs between extremely different sounds (e.g., pure white noise and a low bass tone) can sound thin.
  * Different mutation types (`isim`, `lcm`) behave dynamically and randomly depending on the persistence factor; results can vary between runs.

---

### Spectral Phase Corrugator (`clouds-corrugator`)
A phase-scrambling and amplitude-quantizing (bitcrushing) spectral engine. It decomposes blocks of audio to the frequency domain using FFT, randomizes phase bins, and limits amplitude values to simulated bit-depth steps before overlap-adding back to time domain.

* **Command Syntax:**
  ```bash
  af clouds-corrugator input.wav output.wav [options]
  ```
* **Parameters:**
  * `--phase-scramble`: Phase random randomization scaling factor (`0.0` to `1.0`, default `0.5`, supports envelopes).
  * `--bit-crush`: Amplitude quantization depth in bits (`0` for bypass, `1` to `16`, default `0`).
  * `--fft-size`: FFT window size in samples (default `1024`).

---

**Utility & Advanced DSP Commands**

These commands provide specialized spectral transformations (HyperMammut), image conversions, channel manipulations, pitch shifting, time-domain scrambling, stitching, and fracturing.

### Spectral Processor (`mammut`)
Performs Kjetil Matheussen's HyperMammut algorithm: a single, giant FFT of the entire audio file, applies various operations to the global spectrum, and resynthesizes the audio using inverse FFT.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-r, --stretch-ratio`: Linear spectrum stretch ratio (pitch multiplier). Default is `1.0`.
  * `-p, --stretch-exponent`: Non-linear spectrum stretch exponent. Default is `1.0`.
  * `-f, --wobble-freq`: Wobble modulation cycles across the spectrum. Default is `0.0`.
  * `-a, --wobble-amp`: Wobble modulation amplitude as a fraction of spectrum size. Default is `0.0`.
  * `-s, --bin-shift`: Constant bin shift offset. Default is `0.0`.
  * `-c, --phase-scale`: Phase scale factor. Default is `1.0`.
  * `-d, --phase-shift`: Phase shift offset (radians). Default is `0.0`.
  * `-n, --phase-random`: Phase randomization amount (`0.0` to `1.0`). Default is `0.0`.
  * `-m, --mirror`: Mirror the spectrum (low/high frequency inversion).
  * `--mirror-freq`: C++ style mirror frequency (Hz). Mirrors the spectrum around the given frequency bin (negating imaginary/phase parts).
  * `-b, --swap-blocks`: Divide spectrum into B blocks and reverse block order. Default is `0` (off).
  * `--blockswap-swaps`: Number of random block swaps (stochastic shuffling).
  * `--blockswap-size`: Size of random block swaps as percentage of spectrum size (0.0 to 100.0).
  * `-t, --threshold-db`: Relative threshold level in dB to zero-out low-magnitude bins. Default is `-120.0`.
  * `--threshold-level`: C++ style absolute amplitude threshold level.
  * `--remove-above-threshold`: Remove bins above absolute threshold (noise gate / band-reject) instead of below.
  * `--amp-to-phase-mul`: Amplitude-to-phase modulation factor (rotates phase relative to magnitude).
  * `--deriv-amp-mul`: Derivative amplitude multiplier (sets bin magnitudes to difference between consecutive bins).
  * `--filter-lower`: Filter lower cutoff frequency in Hz (notch/band-reject filter start).
  * `--filter-upper`: Filter upper cutoff frequency in Hz (notch/band-reject filter end).
  * `--filter-sharpness`: Notch filter sharpness/decay multiplier. Default is `10.0`.
  * `--invert-block-size`: Block-wise spectrum inversion size percentage.
  * `--keep-peaks`: Zeroes out all bins except local maxima of magnitude (peaks).
  * `--crossover-prob`: Stochastic channel crossover probability (random swap of left/right bins).
  * `--phase-swap`: Swap phases of left and right stereo channels.
  * `--gain-multiplier`: Scales the overall spectral magnitudes. Default is `1.0`.
  * `--dobler`: Analysis duration doubling factor (0 to 4), pads the file with zeros to double/quadruple/etc. the FFT size.

* **Example usages:**
  * Stretch the spectrum non-linearly (warping pitches) and randomize phase slightly:
    ```bash
    af mammut input.wav output.wav -p 1.2 -n 0.15
    ```
  * Perform a stochastic block swap and keep only spectral peaks:
    ```bash
    af mammut input.wav output.wav --blockswap-swaps 500 --blockswap-size 5.0 --keep-peaks
    ```

* **Potential Issues:**
  * Since this performs a single FFT over the entire file, it requires significant memory for very large files, and removes all temporal timing structures (it treats the entire file as a single complex spectrum).

---

### Spectral Quantization (`spectral-quantization`)
Spectral Quantization effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--num-buckets TEXT   Num Buckets or shape:val envelope`
  * `--frame-length TEXT  Frame Length or shape:val envelope`
  * `--hop-length TEXT    Hop Length or shape:val envelope`

* **Example usage:**
  ```bash
  af spectral-quantization input.wav output.wav
  ```

### Stereo Rotation (`stereo-rotation`)
Stereo Rotation effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--angle TEXT  Angle in degrees or shape:val envelope`

* **Example usage:**
  ```bash
  af stereo-rotation input.wav output.wav
  ```

### Stereo Width (`stereo-width`)
Adjusts the stereo image width of a stereo file using Mid/Side matrix conversion. Supports dynamic parameter envelopes.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the stereo input audio file.
  * `OUTPUT_PATH`: Path to the stereo output audio file.
  * `-w, --width`: Width factor (`0.0` for mono, `1.0` for original width, `>1.0` for expanded width) or `shape:val` envelope. Default is `1.0`.

* **Example usages:**
  * Expand the stereo image width using a parabolic envelope:
    ```bash
    af stereo-width stereo.wav wide.wav --width parabolic:2.0
    ```

---

### Stereo2Mono (`stereo2mono`)
Converts a stereo audio file to mono based on a user-selected channel extraction or mixing mode.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the stereo input audio file.
  * `OUTPUT_PATH`: Path to the mono output audio file.
  * `-m, --mode`: Mono extraction mode: `L` (left channel only), `R` (right channel only), or `L+R` (average of left and right channels). Default is `L+R`.

* **Example usages:**
  * Downmix stereo to mono by averaging both channels:
    ```bash
    af stereo2mono stereo.wav mono.wav --mode L+R
    ```

---

### Tape Delay (`tape_delay`)
An analog tape delay emulator ported from Emmet Hayes' JUCE plugins. Tape delays exhibit mechanical motor variations, which are modeled using LFO speed modulations:
* **Wow**: Slow periodic speed drifts (sine wave LFO, `0.5–2.0 Hz`).
* **Flutter**: Rapid random mechanical variations (lowpass-filtered random noise LFO, `10.0–30.0 Hz`).
* Includes feedback and a lowpass damping filter in the feedback loop.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--time-ms`: Base delay time in milliseconds. Default `300.0`.
  * `--feedback`: Feedback percentage `[0.0, 99.0]`. Default `40.0`.
  * `--wow-rate`: Wow slow speed modulation LFO frequency in Hz. Default `1.0`.
  * `--wow-depth`: Wow modulation sweep depth in milliseconds. Default `2.0`.
  * `--flutter-rate`: Flutter speed modulation frequency in Hz. Default `15.0`.
  * `--flutter-depth`: Flutter modulation sweep depth in milliseconds. Default `0.5`.
  * `--damping`: High-frequency feedback damping factor `[0.0, 0.9]`. Default `0.3`.
  * `--wet-dry`: Wet/dry mix balance `[0.0, 1.0]`. Default `0.5`.
  * `--normalize`: Peak-normalize output to 0 dB.

* **Example usage:**
  ```bash
  af tape-delay input.wav output.wav --time-ms 450.0 --feedback 60.0 --wow-depth 4.0 --flutter-depth 1.0
  ```

---

## Commands & Usage

All commands share a common interface exposed under the `audiofudge` executable. If you want to use the automated command-line tool instead of the interactive TUI, specify a subcommand. You can run `af --help` or `af <command> --help` to inspect arguments.

### Tape Saturation (`tape-saturation`)
Tape Saturation effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--drive TEXT         Drive or shape:val envelope`
  * `--warmth TEXT        Warmth or shape:val envelope`
  * `--output-level TEXT  Output Level or shape:val envelope`

* **Example usage:**
  ```bash
  af tape-saturation input.wav output.wav
  ```

### Temporal Gravity Warp (`temporal-gravity-warp`)
Temporal Gravity Warp effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--gravity-factor TEXT  Gravity Factor or shape:val envelope`
  * `--wet-mix TEXT         Wet Mix or shape:val envelope`

* **Example usage:**
  ```bash
  af temporal-gravity-warp input.wav output.wav
  ```

### Time Reversal (`reverse`)
Reverses the audio file in time (plays backwards).

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.

* **Example usages:**
  * Reverse a sound file:
    ```bash
    af reverse input.wav output.wav
    ```

### Time Slice (`time-slice`)
Time Slice effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--window-size TEXT  Window Size or shape:val envelope`

* **Example usage:**
  ```bash
  af time-slice input.wav output.wav
  ```

### Topological Dynamics Compressor (`topological-dynamics-compressor`)
OUTPUT_PATH Topological Dynamics Compressor effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--threshold TEXT          Threshold or shape:val envelope`
  * `--ratio TEXT              Ratio or shape:val envelope`
  * `--persistence-scale TEXT  Persistence Scale or shape:val envelope`

* **Example usage:**
  ```bash
  af topological-dynamics-compressor input.wav output.wav
  ```

### Variable Quantizer (`variable-quantizer`)
Variable Quantizer effect

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--frame-size TEXT      Frame Size or shape:val envelope`
  * `--hop-size TEXT        Hop Size or shape:val envelope`
  * `--min-quant-bits TEXT  Min Quant Bits or shape:val envelope`
  * `--max-quant-bits TEXT  Max Quant Bits or shape:val envelope`

* **Example usage:**
  ```bash
  af variable-quantizer input.wav output.wav
  ```
### Waveset Distortion (`af cdp distort`)
Manipulates zero-crossing intervals (wavesets) in the time domain by repeating, omitting, reversing, or fracturing zero-crossing cycles.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `-m, --mode`: Distortion mode. Choices: `repeat`, `omit`, `reverse`, `fracture`. Default is `repeat`.
  * `-n, --factor`: Integer factor for the selected mode. Default is `2`.
    * For `repeat`: repeats each waveset $N$ times.
    * For `omit`: keeps only 1 out of $N$ wavesets (silences others).
    * For `reverse`: reverses every $N$-th waveset.
    * For `fracture`: interpolates $N$ times more samples within each waveset (resampling).

* **Example usages:**
  * Repeat zero-crossing wavesets twice:
    ```bash
    af cdp distort input.wav output.wav --mode repeat --factor 2
    ```

* **Potential Issues:**
  * Distortion factor settings larger than 4 on `repeat` or `fracture` will dramatically stretch and texturize the source signal.
  * Omit mode can cause rhythmic gating or tremolo effects based on the waveset frequency.

---

**Mutable Instruments Clouds DSP Commands**

These commands implement high-fidelity Python/NumPy ports of key DSP algorithms from the Mutable Instruments Clouds Eurorack module firmware.

### Waveshaper (`waveshaper`)
Waveshaping distortion based on the Hayes Distortion clipping functions. Applies a non-linear transfer function (soft or hard clipping curves) to the input signal with a drive gain envelope, wet/dry mix, and optional makeup gain.

* **Modes:**
  * `arctan` (default): Arctangent soft-clipping — smooth, gentle saturation.
  * `exp`: Asymmetric exponential soft-clipping — adds subtle harmonic asymmetry.
  * `tanh`: Hyperbolic tangent clipping — the classic "warm" analogue saturation.
  * `cubic`: Cubic polynomial soft-clipping — the MusicDSP standard soft limiter.
  * `hard`: Hard clipping — abrupt digital clipping with bright harmonics.

* **Command-line flags:**
  * `INPUT_PATH`: Path to the input audio file.
  * `OUTPUT_PATH`: Path to the output audio file.
  * `--mode`: Clipping curve mode. Choices: `arctan`, `exp`, `tanh`, `cubic`, `hard`. Default `arctan`.
  * `--drive`: Input drive gain multiplier or `shape:value` envelope. Values > 1 increase saturation. Default `1.0`.
  * `--mix`: Wet/dry crossfade ratio `[0.0, 1.0]` or `shape:value` envelope. Default `1.0` (fully wet).
  * `--makeup-db`: Post-distortion makeup gain in dB. Default `0.0`.

* **Example usages:**
  * Warm tanh saturation with moderate drive:
    ```bash
    af waveshaper input.wav output.wav --mode tanh --drive 3.0 --makeup -3.0
    ```
  * Hard clipping with a rising drive envelope:
    ```bash
    af waveshaper input.wav output.wav --mode hard --drive linear_rise:8.0 --mix 0.5
    ```

* **Potential Issues:**
  * High drive values (>16.0) will saturate nearly all dynamics. Use `--makeup-db` to trim level.
  * The `mix` envelope allows blending back in the dry signal; setting it below 1.0 is useful for parallel saturation.

---

**CDP Command Group (`cdp`)**

A suite of sound transformation commands based on algorithms from the Composers' Desktop Project (CDP). They are accessed under the `af cdp` command namespace:

