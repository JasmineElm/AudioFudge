# AudioFudge DSP Functions & Usage Guide

This document describes each DSP function available in the AudioFudge Python application, including their command-line flags, example usages, and potential issues.

## Effect Source Index

Every TUI effect is listed below with its original source family.

- SoundHack (ported in AudioFudge): `pvoc`, `binaural`, `convolve`, `mutate`, `ringmod`, `dynamics`, `chebyshev`, `decimate`, `matrix`, `delay`, `pitchdelay`, `bubbler`, `morphfilter`, `compand`, `resample`, `reverse`, `mono2stereo`, `stereo2mono`, `stereo_width`, `pitchshift`, `recombine`, `stitch`, `fracture`, `amplitude`
- Paulstretch (Nasca Octavian Paul): `paulstretch`
- CDP (Composers Desktop Project): `cdp_distort`, `cdp_blur`, `cdp_formants`, `cdp_combine`, `cdp_texture`
- HyperMammut (HM) family: `mammut`, `mammut_combsplit`, `mammut_split_real_imag`, `mammut_multiply`, `image2sound2image`
- Moog Ladder Filters (MoogLadders by ddiakopoulos): `moog_ladder`
- Classical Reverb Models (reverb-algorithms / FDN): `moorer_reverb`, `fdn_reverb`, `freeverb`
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

Adjusts the volume/amplitude of an audio file, with optional equal-loudness modeling.

* **Command-line flags:**

```text
Options:
  --gain TEXT                   Volume gain adjustment in dB (float or
                                shape:val envelope)
  --normalize / --no-normalize  Enable peak normalization
  --loudness                    Apply ISO 226 equal-loudness curve matching
                                the gain change
  --ref-level FLOAT             Equal loudness reference level in phons
  --help                        Show this message and exit.
```

* **Example usage:**

```bash
Usage: af amplitude [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Auto Tune (`auto-tune`)

Apply an auto-tune effect using librosa.pyin with frame-based pitch correction.

* **Command-line flags:**

```text
Options:
  --scale TEXT   Musical scale (e.g. chromatic, major, minor)
  --depth FLOAT  Correction strength (0-1)
  --help         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af auto-tune [OPTIONS] IN_PATH OUT_PATH
```
### Beat Cutter (`clouds-beatcutter`)

clouds: looping delay and beat repeat slicer

* **Command-line flags:**

```text
Options:
  --loop-len-ms FLOAT    Loop segment window length in milliseconds
  --slice-count INTEGER  Number of slices inside loop window
  --speed TEXT           Grain playback speed multiplier or envelope
  --reverse              Play subdivisions backward
  --scratch TEXT         Manual scrubbing position sweep or envelope
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af clouds-beatcutter [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Binaural Spatializer (`binaural`)

Binaural Spatializer using HRTF convolutions.

* **Command-line flags:**

```text
Options:
  -a, --angle FLOAT               Azimuth angle in degrees (0 to 360)
  -e, --elevation [elevated|ear_level|lowered]
                                  Elevation height
  -t, --trajectory PATH           Path to text file containing angle
                                  trajectory (one angle per line)
  --normalize / --no-normalize    Normalize the output audio
  --earwax                        Apply earwax headphone crosstalk correction
                                  filter
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af binaural [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Extend (`cdp extend`)

CDP extend: extends the duration of a sound by iterating or zigzagging grains.

* **Command-line flags:**

```text
Options:
  --mode [iterate|zigzag]  Extension mode.
  --factor FLOAT           Time extension factor.
  --grain-size-ms FLOAT    Grain size in ms.
  --help                   Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp extend [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Filter (`cdp filter`)

CDP filter: sweeping spectral filter.

* **Command-line flags:**

```text
Options:
  --filter-type [bandpass|notch]  Filter type.
  --start-hz FLOAT                Start frequency in Hz.
  --end-hz FLOAT                  End frequency in Hz.
  --fft-size INTEGER              FFT size.
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp filter [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Focus (`cdp focus`)

CDP focus: increases the magnitude of dominant spectral peaks while suppressing weaker bins.

* **Command-line flags:**

```text
Options:
  --mode [focus]      Focus mode.
  --intensity FLOAT   Intensity of the focus.
  --fft-size INTEGER  FFT size.
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp focus [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Hilite (`cdp hilite`)

CDP hilite: analyzes the spectrum and leaves only a specific number of the loudest frequency tracks.

* **Command-line flags:**

```text
Options:
  --mode [trace]        Hilite mode.
  --num-tracks INTEGER  Number of tracks to keep.
  --fft-size INTEGER    FFT size.
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp hilite [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Morph (`cdp morph`)

CDP morph: morphs one sound into another.

* **Command-line flags:**

```text
Options:
  --morph-type [linear|exponential]
                                  Morph type.
  --fft-size INTEGER              FFT size.
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp morph [OPTIONS] INPUT_PATH INPUT_PATH2 OUTPUT_PATH
```
### CDP Pitch (`cdp pitch`)

CDP pitch: transposes the pitch of the audio using a time-domain granular approach.

* **Command-line flags:**

```text
Options:
  --mode [transp]        Pitch mode.
  --semitones FLOAT      Pitch shift in semitones.
  --grain-size-ms FLOAT  Grain size in ms.
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp pitch [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Pvoc (`cdp pvoc`)

CDP pvoc: acts as a spectral extractor or brick-wall FFT bandpass.

* **Command-line flags:**

```text
Options:
  --mode [extract]    PV mode.
  --lo-bin INTEGER    Lowest bin.
  --hi-bin INTEGER    Highest bin.
  --fft-size INTEGER  FFT size.
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp pvoc [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Repitch (`cdp repitch`)

CDP repitch: repitches the audio by analyzing zero-crossing wavesets and resampling them.

* **Command-line flags:**

```text
Options:
  --mode [quantize]  Repitch mode.
  --target-hz FLOAT  Target frequency in Hz.
  --help             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp repitch [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Strange (`cdp strange`)

CDP strange: strange spectral operations like spectral inversion.

* **Command-line flags:**

```text
Options:
  --mode [invert]     Strange mode.
  --mix FLOAT         Dry/wet mix.
  --fft-size INTEGER  FFT size.
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp strange [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### CDP Stretch (`cdp stretch`)

CDP stretch: stretches the audio in the time domain using granular synthesis.

* **Command-line flags:**

```text
Options:
  --mode [time]           Stretch mode.
  --stretch-factor FLOAT  Time stretch multiplier.
  --grain-size-ms FLOAT   Grain size in ms.
  --help                  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp stretch [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Chebyshev Waveshaper (`chebyshev`)

Chebyshev Waveshaper (harmonic waveshaping).

* **Command-line flags:**

```text
Options:
  -g, --harmonics TEXT  Comma-separated dB values for 1st, 2nd, 3rd, 4th, 5th,
                        7th harmonics
  --makeup FLOAT        Makeup gain in dB
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af chebyshev [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Clouds Diffuser (`clouds-diffuser`)

clouds: multi-stage series all-pass transient diffuser

* **Command-line flags:**

```text
Options:
  --size INTEGER      Number of all-pass stages in series cascade [1, 8]
  --coefficient TEXT  All-pass reflection feedback coefficient or envelope
  --delay-ms TEXT     Base delay time in ms for first stage or envelope
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af clouds-diffuser [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Clouds Reverb (`clouds-reverb`)

clouds: Griesinger/Dattorro feedback delay network plate reverb

* **Command-line flags:**

```text
Options:
  --room-size TEXT  Feedback loop decay rate [0, 1] or envelope
  --damping TEXT    High frequency damping/absorption [0, 1] or envelope
  --diffusion TEXT  Allpass filter coefficients [0, 1] or envelope
  --lfo-rate FLOAT  Modulation LFO sweep speed multiplier
  --wet-dry FLOAT   Wet/Dry signal balance [0, 1]
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af clouds-reverb [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Comb Splitter (`mammut-combsplit`)

HyperMammut Comb Splitter.
Splits the FFT spectrum of the input file into multiple files
using a comb pattern based on block-size.

* **Command-line flags:**

```text
Options:
  -b, --block-size INTEGER  Comb filter block size in bins
  -n, --num-files INTEGER   Number of split output files to generate
  --help                    Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mammut-combsplit [OPTIONS] INPUT_PATH
```
### Compressor (`compressor`)

compressor: Dynamic range compressor with variable knee and envelope detection

* **Command-line flags:**

```text
Options:
  --threshold FLOAT   Threshold level in dB [-60.0, 0.0]
  --ratio FLOAT       Compression slope ratio [1.0, 20.0]
  --attack-ms FLOAT   Attack time in milliseconds [0.1, 100.0]
  --release-ms FLOAT  Release time in milliseconds [10.0, 1000.0]
  --knee-width FLOAT  Soft-knee compression range in dB [0.0, 20.0]
  --makeup FLOAT      Output makeup gain boost in dB [0.0, 24.0]
  --normalize         Peak-normalize output to 0 dB
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af compressor [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Crusher (`crusher`)

crusher processing

* **Command-line flags:**

```text
Options:
  --normfreq TEXT  normfreq
  --bits TEXT      bits
  --help           Show this message and exit.
```

* **Example usage:**

```bash
Usage: af crusher [OPTIONS] IN_PATH OUT_PATH
```
### Decimator / Bitcrusher (`decimate`)

Decimator / Bitcrusher (bit reduction and downsampling).

* **Command-line flags:**

```text
Options:
  -d, --depth FLOAT  Bit depth (1.0 to 24.0)
  -f, --folds FLOAT  Downsampling folds (0.0 to 8.0)
  --help             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af decimate [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Time Slice (`time-slice`)

* **Command-line flags:**

```text
Options:
  -s, --slice-length INTEGER  Length of each slice in milliseconds
  -t, --threshold FLOAT       Silence threshold in dB (-100 to 0)
  --help                      Show this message and exit.
```

* **Example usage:**

```bash
Usage: af time-slice [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Cepstral (`cepstral`)

Apply real cepstrum liftering for formants or pitch extraction.

* **Command-line flags:**

```text
Options:
  --action [formants|pitch]  Liftering action: formants (envelope) or pitch (fine-structure)
  --lifter-cutoff INTEGER    Cutoff in quefrency bins
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cepstral [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### FlipFreq (`flip-freq`)

Flip and shift frequencies spectrally.

* **Command-line flags:**

```text
Options:
  --mid-freq FLOAT      Center frequency in Hz
  --shift-freq FLOAT    Post-flip frequency shift in Hz
  --no-flip             Disable spectral flipping (only apply shifting and scaling)
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af flip-freq [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### LogFreq (`log-freq`)

Map frequencies logarithmically.

* **Command-line flags:**

```text
Options:
  --lo-freq FLOAT       Lower frequency bound in Hz
  --hi-freq FLOAT       Upper frequency bound in Hz
  --rand-phase          Randomize phase for a smeared texture
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af log-freq [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Smear (`smear`)

Apply spectral smearing or freezing.

* **Command-line flags:**

```text
Options:
  --mode [smear|freeze]      Smear or freeze mode
  --decay-time FLOAT         Decay time in seconds (for smear mode)
  --dry-apply [none|subtract|threshold] Dry application mode
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af smear [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Tarnish (`tarnish`)

Isolate or remove harmonics dynamically.

* **Command-line flags:**

```text
Options:
  --lo-freq FLOAT            Lower frequency bound in Hz
  --hi-freq FLOAT            Upper frequency bound in Hz
  --mode [overtones|all]     Isolate overtones or all harmonics
  --residual                 Return the removed parts instead
  --no-min-phase             Disable minimum-phase reconstruction
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af tarnish [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Mindmachine (`mindmachine`)

Morph two audio signals together by interleaving their cepstra.

* **Command-line flags:**

```text
Options:
  --angle FLOAT              Shift angle in percent (0-100)
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mindmachine [OPTIONS] IN_PATH1 IN_PATH2 OUTPUT_PATH
```

### Extrapolate (`extrapolate`)

Extrapolate high frequencies from lower frequencies using LPC.

* **Command-line flags:**

```text
Options:
  --lo-freq FLOAT            Lower bound of source band
  --hi-freq FLOAT            Upper bound of source band
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af extrapolate [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Shrink (`shrink`)

Scale the frequency spectrum (pitch shift without phase vocoder).

* **Command-line flags:**

```text
Options:
  --mode [shrink|expand]     Scaling mode
  --factor [2|4|8|16]        Scaling factor
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af shrink [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Percussion (`percussion`)

Generalized cepstrum lifter to manipulate phase (e.g. minimum-phase transformation).

* **Command-line flags:**

```text
Options:
  --causal FLOAT             Weight for positive quefrencies
  --anticausal FLOAT         Weight for negative quefrencies
  --dc FLOAT                 Weight for DC quefrency
  --nyquist FLOAT            Weight for Nyquist quefrency
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af percussion [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Zoom (`zoom`)

Spectral cropping and decimation (shifts pitch up and time compresses).

* **Command-line flags:**

```text
Options:
  --factor [2|4|8|16]        Zoom factor
  --target-freq FLOAT        Frequency to center the zoom on
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af zoom [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Contrast (`contrast`)

Exaggerates the differences between spectral peaks and valleys.

* **Command-line flags:**

```text
Options:
  --contrast-db FLOAT        Strength of contrast exaggeration (dB)
  --max-boost FLOAT          Maximum allowed gain boost (dB)
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af contrast [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Spectral Convolve (`spectral-convolve`)

Performs convolution along the frequency axis of the STFT.

* **Command-line flags:**

```text
Options:
  --mode [circular|expand|multiply]  Convolution mode
  --help                             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af spectral-convolve [OPTIONS] INPUT_PATH MODULATOR_PATH OUTPUT_PATH
```

### Spectral Envelope (`spectral-envelope`)

Extracts the spectral envelope (formants) by low-pass filtering the complex cepstrum.

* **Command-line flags:**

```text
Options:
  --gain FLOAT               Gain adjustment (dB)
  --invert                   Invert the extracted envelope
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af spectral-envelope [OPTIONS] INPUT_PATH OUTPUT_PATH
```











### Dynamics Compander (`compand`)

Dynamics Compander (time-domain compressor/expander/gate).

* **Command-line flags:**

```text
Options:
  -r, --ratio FLOAT      Compression ratio (values < 1.0 compress, > 1.0
                         expand)
  -t, --threshold FLOAT  Threshold in dB (-96.0 to 0.0)
  -a, --attack FLOAT     Attack time in ms (1.0 to 100.0)
  -s, --release FLOAT    Release time in ms (100.0 to 2000.0)
  --knee FLOAT           Soft knee width (0.0 to 1.0)
  --makeup FLOAT         Makeup gain in dB
  --detect [peak|rms]    Detection mode
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af compand [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### FDN Reverb (`fdn_reverb`)

fdn-reverb: 12-channel Feedback Delay Network (FDN) algorithmic reverb

* **Command-line flags:**

```text
Options:
  --t60 FLOAT      Decay time in seconds to reach -60 dB
  --damping FLOAT  HF loop damping parameter [0.01, 0.99]
  --wet-dry FLOAT  Wet/dry mix balance [0.0, 1.0]
  --normalize      Peak-normalize output to 0 dB
  --help           Show this message and exit.
```

* **Example usage:**

```bash
Usage: af fdn-reverb [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Feed-Forward Delay (`feedforward`)

feedforward: Feed-Forward Delay (Comb Filter)

* **Command-line flags:**

```text
Options:
  --delay-ms TEXT  Delay time in ms
  --wet-dry TEXT   Wet/dry mix (0.0 to 1.0)
  --normalize      Peak-normalize output
  --help           Show this message and exit.
```

* **Example usage:**

```bash
Usage: af feedforward [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Fractional Calculus Compressor (`fractional-calculus-compressor`)

fractional-calculus-compressor processing

* **Command-line flags:**

```text
Options:
  --threshold TEXT  threshold
  --ratio TEXT      ratio
  --alpha TEXT      alpha
  --attack TEXT     attack
  --release TEXT    release
  --glow TEXT       glow
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af fractional-calculus-compressor [OPTIONS] IN_PATH OUT_PATH
```
### Fracture File (`fracture`)

Splits an audio file into multiple uniquely named padded outputs.

* **Command-line flags:**

```text
Options:
  --split-by [length|threshold|vad]
                                  Split mode: by fixed length, silence
                                  threshold, or Voice Activity Detection (VAD)
  --length TEXT                   Chunk length in milliseconds or shape:val
                                  envelope (for split-by=length)
  --percent / --ms                Interpret --length as a percentage of input
                                  duration when split-by=length
  --threshold FLOAT               Silence or VAD threshold in dB
  --start FLOAT                   Start time in seconds to pre-trim the audio
  --duration FLOAT                Duration in seconds to pre-trim the audio
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af fracture [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Frequency Splicer (`frequency-splicer`)

frequency-splicer processing

* **Command-line flags:**

```text
Options:
  --interval-type TEXT  interval_type
  --base-freq TEXT      base_freq
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af frequency-splicer [OPTIONS] IN_PATH OUT_PATH
```
### Glitch (`glitch`)

glitch processing

* **Command-line flags:**

```text
Options:
  --sample-rate TEXT  sample_rate
  --n-segments TEXT   n_segments
  --intensity TEXT    intensity
  --loop-length TEXT  loop_length
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af glitch [OPTIONS] IN_PATH OUT_PATH
```
### Granular Delay / Bubbler (`bubbler`)

Granular Delay / Bubbler (dense randomized granular delay).

* **Command-line flags:**

```text
Options:
  -t, --time FLOAT         Base delay time in ms
  -d, --density FLOAT      Grain density (0.0 to 1.0)
  --grain-size FLOAT       Grain size factor (0.0 to 1.0)
  --grain-size-var FLOAT   Grain size variation (0.0 to 1.0)
  --grain-start-var FLOAT  Grain start variation (0.0 to 1.0)
  --time-var FLOAT         Time variation (0.0 to 1.0)
  --reversal FLOAT         Grain reversal probability (0.0 to 1.0)
  --pitch-shift FLOAT      Pitch shift in semitones
  --pitch-var FLOAT        Pitch variation in semitones
  -f, --feedback FLOAT     Feedback percentage (0.0% to 200.0%)
  --filter-freq FLOAT      Feedback filter frequency in Hz
  --resonance FLOAT        Feedback filter resonance percentage
  --help                   Show this message and exit.
```

* **Example usage:**

```bash
Usage: af bubbler [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Granular Synthesis (`granular`)

granular: Granular Synthesis Effect

* **Command-line flags:**

```text
Options:
  --grain-length-ms FLOAT         Grain length in ms
  --density FLOAT                 Grains per second
  --jitter-ms FLOAT               Jitter in ms
  --position-distribution [uniform|gaussian]
                                  Jitter distribution
  --pitch-range FLOAT             Random pitch shift range in semitones
  --time-stretch FLOAT            Time stretch factor (1.0 = normal)
  --reverse-prob FLOAT            Probability of reversing a grain (0.0 to
                                  1.0)
  --pan-spread FLOAT              Stereo pan spread (0.0 to 1.0)
  --cross-correlation             Enable zero-crossing alignment
  --normalize                     Peak-normalize output
  --output-length-s FLOAT         Force output length in seconds
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af granular [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Image <-> Sound (`image2sound2image`)

HyperMammut Image-to-Sound and Sound-to-Image converter.
If the input is an audio file, it converts it to a grayscale image.
If the input is an image file, it converts it to a WAV audio file.

* **Command-line flags:**

```text
Options:
  -sr, --samplerate INTEGER  Sample rate for output sound (when converting
                             image -> sound)
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af image2sound2image [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Independent Formant Shifter (`af cdp formants`)

Independent Formant Shifter (independent shift of spectral envelope formants).

* **Command-line flags:**

```text
Options:
  -s, --shift FLOAT       Formant shift factor (e.g. 1.5 to shift up, 0.7 to
                          shift down)
  -l, --lifter INTEGER    Number of low cepstral coefficients to keep for
                          envelope extraction
  -f, --fft-size INTEGER  FFT size
  --help                  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp formants [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Lofi (`lofi`)

lofi processing

* **Command-line flags:**

```text
Options:
  --drive TEXT                drive
  --quantize-q TEXT           quantize_q
  --reduced-sample-rate TEXT  reduced_sample_rate
  --kbps-rate TEXT            kbps_rate
  --mp3-iterations TEXT       mp3_iterations
  --help                      Show this message and exit.
```

* **Example usage:**

```bash
Usage: af lofi [OPTIONS] IN_PATH OUT_PATH
```
### Melt Spectrum (`melt-spectrum`)

melt-spectrum processing

* **Command-line flags:**

```text
Options:
  --slice-size TEXT  slice_size
  --help             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af melt-spectrum [OPTIONS] IN_PATH OUT_PATH
```
### Mid/Side Matrix Mixer (`matrix`)

Mid/Side Matrix Mixer (encode L/R to M/S or decode M/S to L/R).

* **Command-line flags:**

```text
Options:
  -d, --direction [lr2ms|ms2lr]  Conversion direction
  --mid-gain FLOAT               Mid channel gain in dB (-12.0 to 12.0)
  --side-gain FLOAT              Side channel gain in dB (-12.0 to 12.0)
  --help                         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af matrix [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Modulated Feedback Delay (`delay`)

Modulated Feedback Delay (LFO, envelope mod, feedback filter, and soft clipping).

* **Command-line flags:**

```text
Options:
  -t, --time FLOAT                Delay time in ms (1.0 to 5000.0)
  -f, --feedback FLOAT            Feedback percentage (0.0% to 200.0%)
  --feedback-invert               Invert feedback phase
  --mod-speed FLOAT               LFO speed in Hz (0.01 to 10.0)
  --mod-depth FLOAT               LFO depth percentage (0.0% to 100.0%)
  --mod-shape [sine|triangle|square|rampup|rampdown|random]
                                  LFO waveform shape
  --env-mod FLOAT                 Envelope modulation depth (0.0 to 1.0)
  --filter-freq FLOAT             Lowpass filter cutoff frequency in Hz
  --resonance FLOAT               Lowpass filter resonance percentage (0.0% to
                                  100.0%)
  --heads [1|2]                   Number of read heads
  --freeze                        Freeze the delay buffer
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af delay [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Mono to Stereo (`mono2stereo`)

Creates a synthetic, wide stereo image from a mono source by modulating amplitude differentially across frequency bands (pseudo-stereo synthesis).

* **Command-line flags:**

```text
Options:
  --hi-depth FLOAT           High freq stereo depth (dB)
  --lo-depth FLOAT           Low freq stereo depth (dB)
  --bandwidth FLOAT          Bandwidth control for alternating panning
  --phase-mod / --no-phase-mod Enable LFO phase motion
  --phase-mod-freq FLOAT     LFO frequency in Hz
  --gain FLOAT               Total gain (dB)
  --help                     Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mono2stereo [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Moog Ladder Filter (`moog_ladder`)

moog-ladder: 4-pole Moog ladder lowpass filter with selectable circuit models

* **Command-line flags:**

```text
Options:
  --cutoff TEXT                   Cutoff frequency in Hz or envelope
  --resonance TEXT                Resonance / feedback 0.0 - 1.0 or envelope
  --model [krajeski|huovilainen|stilson|musicdsp|improved]
                                  Circuit topology model name
  --drive FLOAT                   Input gain/drive multiplier
  --normalize                     Peak-normalize output to 0 dB
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af moog-ladder [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Moorer Reverb (`moorer_reverb`)

moorer-reverb: James A. Moorer's classic 1979 resonant room/plate reverb

* **Command-line flags:**

```text
Options:
  --room-size FLOAT  Feedback loop decay rate [0.1, 0.99]
  --damping FLOAT    HF damping factor [0.0, 0.8]
  --wet-dry FLOAT    Wet/dry mix balance [0.0, 1.0]
  --width FLOAT      Stereo width scaling factor [0.0, 2.0]
  --normalize        Peak-normalize output to 0 dB
  --help             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af moorer-reverb [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Multiband Distortion (`multiband_distortion`)

multiband-distortion: Multiband saturator waveshaper split by frequency crossover bands

* **Command-line flags:**

```text
Options:
  --freq1 FLOAT       Low-to-Mid crossover split frequency in Hz
  --freq2 FLOAT       Mid-to-High crossover split frequency in Hz
  --drive-low FLOAT   Saturation drive multiplier for Low band
  --drive-mid FLOAT   Saturation drive multiplier for Mid band
  --drive-high FLOAT  Saturation drive multiplier for High band
  --wet-dry FLOAT     Wet/dry mix balance [0.0, 1.0]
  --normalize         Peak-normalize output to 0 dB
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af multiband-distortion [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Multiply (`mammut-multiply`)

HyperMammut Load and Multiply (Cross-Synthesis).
Combines the spectrum of the loaded audio file with a second sound file in the spectral domain.

* **Command-line flags:**

```text
Options:
  -m, --mode [convolve|correlate|fun|a_b|phase_amp]
                                  Multiplication mode
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mammut-multiply [OPTIONS] INPUT_PATH MULTIPLY_PATH OUTPUT_PATH
```
### Negative Audio (`negative-audio`)

negative-audio processing

* **Command-line flags:**

```text
Options:
  --threshold TEXT   threshold
  --ratio TEXT       ratio
  --attack-ms TEXT   attack_ms
  --release-ms TEXT  release_ms
  --help             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af negative-audio [OPTIONS] IN_PATH OUT_PATH
```
### Offline Texture Generator (`af cdp texture`)

Offline Texture Generator (granular acoustic cloud scattering).

* **Command-line flags:**

```text
Options:
  -d, --density FLOAT      Number of grains generated per second
  -g, --grain-dur FLOAT    Average grain duration in seconds
  --dur FLOAT              Total output duration in seconds
  -s, --pitch-shift FLOAT  Average pitch shift of grains in semitones
  --pitch-var FLOAT        Pitch shift random variation in semitones
  --pan-var FLOAT          Panning variation (0.0 to 1.0)
  --help                   Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp texture [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Paulstretch (`paulstretch`)

Paul's Extreme Sound Stretch (Paulstretch) algorithm.
Optimized for extreme time stretching.

* **Command-line flags:**

```text
Options:
  -s, --stretch FLOAT RANGE      Stretch factor (e.g. 50.0 to stretch by 50x)
                                 [x>=1e-06]
  -w, --window-size FLOAT RANGE  Window size in seconds  [x>=1e-06]
  --help                         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af paulstretch [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Phase Vocoder (`pvoc`)

Phase Vocoder processing for time stretching and pitch shifting.

* **Command-line flags:**

```text
Options:
  -s, --stretch FLOAT RANGE       Time stretch factor (e.g. 2.0 to double
                                  duration)  [x>=1e-06]
  -p, --shift TEXT                Pitch shift factor in semitones or shape:val
                                  envelope
  -w, --window-type [hamming|vonhann|kaiser|ramp|rectangle|sinc|triangle]
                                  Window type
  -f, --fft-size INTEGER RANGE    FFT size (e.g. 512, 1024, 2048, 4096)
                                  [x>=2]
  -o, --overlap INTEGER RANGE     Overlap factor (analysis window size / hop
                                  size)  [x>=1]
  -l, --phase-locking             Enable identity-phase-locking across bands
  --gate-thresh FLOAT             Spectral gate threshold in dB
  --gate-ratio FLOAT RANGE        Spectral gate masking ratio (0.0 to 1.0)
                                  [0.0<=x<=1.0]
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af pvoc [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Phase Vocoder Pitch Shifter (`pitchshift`)

Shifts the pitch of the audio file in semitones while preserving duration.

* **Command-line flags:**

```text
Options:
  -s, --shift TEXT  Pitch shift in semitones or shape:val envelope
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af pitchshift [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Pitch Drift (`pitch-drift`)

pitch-drift processing

* **Command-line flags:**

```text
Options:
  --sample-rate TEXT  sample_rate
  --drift-depth TEXT  drift_depth
  --drift-rate TEXT   drift_rate
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af pitch-drift [OPTIONS] IN_PATH OUT_PATH
```
### Pitch Flutter (`pitch-flutter`)

pitch-flutter processing

* **Command-line flags:**

```text
Options:
  --sample-rate TEXT  sample_rate
  --base-rate TEXT    base_rate
  --rate-diff TEXT    rate_diff
  --depth TEXT        depth
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af pitch-flutter [OPTIONS] IN_PATH OUT_PATH
```
### Pitch-Shifting Delay (`pitchdelay`)

Pitch-Shifting Delay (dual crossfading delay lines).

* **Command-line flags:**

```text
Options:
  -t, --time FLOAT      Delay base time in ms (10.0 to 1000.0)
  -s, --shift FLOAT     Pitch shift in semitones (-36.0 to 36.0)
  -f, --feedback FLOAT  Feedback percentage (0.0% to 200.0%)
  --loop-depth FLOAT    Loop window size percentage (10.0% to 100.0%)
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af pitchdelay [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Randomized Chunk Recombiner (`recombine`)

Splits the audio into chunks and recombines them in a random permutation.

* **Command-line flags:**

```text
Options:
  -c, --chunk-size FLOAT  Chunk size in milliseconds
  --seed INTEGER          Random seed for reproducible shuffling
  --randomize-size        Randomize size of each chunk between 50% and 150% of
                          the chunk-size
  --size-seed INTEGER     Random seed for reproducible size randomization
  --help                  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af recombine [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Real/Imag Splitter (`mammut-split-real-imag`)

HyperMammut Real/Imaginary Splitter.
Splits the FFT spectrum of the input file into Real-only and Imaginary-only
components and resynthesizes each to a separate file.

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mammut-split-real-imag [OPTIONS] INPUT_PATH
```
### Resample (`resample`)

Resamples the audio file to a new target sample rate and/or converts its bit depth.

* **Command-line flags:**

```text
Options:
  -sr, --target-sr INTEGER       Target sample rate (Hz)
  -bd, --bit-depth [8|16|24|32]  Target bit depth (bits) (optional)
  --help                         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af resample [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Ring Modulation (`ringmod`)

Ring modulate an input file with a modulator file.

* **Command-line flags:**

```text
Options:
  -w, --window-type [hamming|vonhann|kaiser|ramp|rectangle|sinc|triangle]
                                  Smoothing window type
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af ringmod [OPTIONS] INPUT_PATH MODULATOR_PATH OUTPUT_PATH
```
### Sequential File Stitcher (`stitch`)

Stitches two audio files together sequentially.

* **Command-line flags:**

```text
Options:
  --target-sr INTEGER             Target sample rate in Hz (optional)
  --bit-depth [8|16|24|32]        Target bit depth (optional)
  --fade FLOAT                    Crossfade duration in milliseconds (0.0 for
                                  none)
  --fade-type [triangular|cosine_2|cosine_4]
                                  Fade-in/out shape (triangular, cosine_2,
                                  cosine_4)
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af stitch [OPTIONS] INPUT_PATH_A INPUT_PATH_B OUTPUT_PATH
```
### SoX Allpass Filter (`sox-allpass`)

sox: allpass filter

* **Command-line flags:**

```text
Options:
  --frequency TEXT  Cutoff frequency in Hz
  --q TEXT          Resonance Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-allpass [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Bandpass Filter (`sox-bandpass`)

sox: bandpass filter

* **Command-line flags:**

```text
Options:
  --frequency TEXT  Cutoff frequency in Hz
  --q TEXT          Resonance Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-bandpass [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Bandreject Notch Filter (`sox-bandreject`)

sox: notch bandreject filter

* **Command-line flags:**

```text
Options:
  --frequency TEXT  Cutoff frequency in Hz
  --q TEXT          Resonance Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-bandreject [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Biquad Filter (`sox-biquad`)

sox: arbitrary biquad filter

* **Command-line flags:**

```text
Options:
  --b0 FLOAT  b0 numerator coefficient
  --b1 FLOAT  b1 numerator coefficient
  --b2 FLOAT  b2 numerator coefficient
  --a0 FLOAT  a0 denominator coefficient
  --a1 FLOAT  a1 denominator coefficient
  --a2 FLOAT  a2 denominator coefficient
  --help      Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-biquad [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Cascading Echoes (`sox-echoes`)

sox: series cascading echoes

* **Command-line flags:**

```text
Options:
  --gain-in FLOAT   Input level gain
  --gain-out FLOAT  Output level gain
  --delays TEXT     Comma-separated delay times in ms
  --decays TEXT     Comma-separated delay feedback decays
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-echoes [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX CD De-emphasis Filter (`sox-deemph`)

sox: deemph playback EQ filter

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-deemph [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Chorus (`sox-chorus`)

sox: chorus ensemble effect

* **Command-line flags:**

```text
Options:
  --delay FLOAT  Base voice delay in ms
  --depth FLOAT  Modulation sweep depth in ms
  --speed FLOAT  Sweep LFO speed in Hz
  --help         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-chorus [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Contrast Enhancement (`sox-contrast`)

sox: dynamic phase contrast enhancer

* **Command-line flags:**

```text
Options:
  --contrast FLOAT  Contrast enhancement factor [0, 100]
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-contrast [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX DC Offset Shift (`sox-dcshift`)

sox: DC offset shift

* **Command-line flags:**

```text
Options:
  --shift FLOAT         DC shift offset in range [-1.0, 1.0]
  --limiter-gain FLOAT  Limiter gain to prevent clipping
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-dcshift [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Echo (`sox-echo`)

sox: multi-tap echo

* **Command-line flags:**

```text
Options:
  --gain-in FLOAT   Input volume scaler
  --gain-out FLOAT  Output volume scaler
  --delays TEXT     Comma-separated delay times in ms
  --decays TEXT     Comma-separated tap decays
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-echo [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Equalizer (`sox-equalizer`)

sox: equalizer peaking filter

* **Command-line flags:**

```text
Options:
  --frequency TEXT  Center frequency in Hz
  --q TEXT          Bandwidth Q
  --gain TEXT       Band gain in dB
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-equalizer [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Fade (`sox-fade`)

sox: fade-in and/or fade-out audio

* **Command-line flags:**

```text
Options:
  --fade-in FLOAT              Fade-in duration in seconds
  --fade-out FLOAT             Fade-out duration in seconds
  --fade-type [linear|cosine]  Fade curve type
  --help                       Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-fade [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Flanger (`sox-flanger`)

sox: modulated flanger delay

* **Command-line flags:**

```text
Options:
  --delay FLOAT     Base delay in ms
  --depth FLOAT     Modulation sweep depth in ms
  --speed TEXT      Sweep LFO speed in Hz
  --feedback FLOAT  Feedback percent (0 to 95)
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-flanger [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX High-Shelf Treble Filter (`sox-treble`)

sox: high-shelf filter

* **Command-line flags:**

```text
Options:
  --gain TEXT       Shelf gain in dB
  --frequency TEXT  Shelf cutoff frequency in Hz
  --q TEXT          Shelf slope Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-treble [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Highpass Filter (`sox-highpass`)

sox: highpass filter

* **Command-line flags:**

```text
Options:
  --frequency TEXT  Cutoff frequency in Hz
  --q TEXT          Resonance Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-highpass [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Hilbert Transform (`sox-hilbert`)

sox: Hilbert transform 90-degree phase shift

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-hilbert [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Low-Shelf Bass Filter (`sox-bass`)

sox: low-shelf filter

* **Command-line flags:**

```text
Options:
  --gain TEXT       Shelf gain in dB
  --frequency TEXT  Shelf cutoff frequency in Hz
  --q TEXT          Shelf slope Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-bass [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Lowpass Filter (`sox-lowpass`)

sox: lowpass filter

* **Command-line flags:**

```text
Options:
  --frequency TEXT  Cutoff frequency in Hz
  --q TEXT          Resonance Q
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-lowpass [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Multiband Compander (`sox-mcompand`)

sox: 3-band multiband compander

* **Command-line flags:**

```text
Options:
  --crossover1 FLOAT   Low-to-mid crossover frequency in Hz
  --crossover2 FLOAT   Mid-to-high crossover frequency in Hz
  --low-ratio FLOAT    Low band compand ratio
  --low-thresh FLOAT   Low band compand threshold in dB
  --mid-ratio FLOAT    Mid band compand ratio
  --mid-thresh FLOAT   Mid band compand threshold in dB
  --high-ratio FLOAT   High band compand ratio
  --high-thresh FLOAT  High band compand threshold in dB
  --help               Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-mcompand [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Noise Profiler (`sox-noiseprof`)

sox: noise profiling tool

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-noiseprof [OPTIONS] INPUT_PATH PROFILE_PATH
```
### SoX Noise Reduction (`sox-noisered`)

sox: noise reduction using spectral subtraction

* **Command-line flags:**

```text
Options:
  --amount FLOAT  Noise reduction amount (0.0 to 1.0)
  --help          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-noisered [OPTIONS] INPUT_PATH PROFILE_PATH OUTPUT_PATH
```
### SoX OOPS (`sox-oops`)

sox: Out-of-Phase Stereo effect

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-oops [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Overdrive (`sox-overdrive`)

sox: overdrive distortion

* **Command-line flags:**

```text
Options:
  --gain TEXT    Drive gain in dB
  --colour TEXT  Distortion colour factor
  --help         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-overdrive [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Pad (`sox-pad`)

sox: prepend/append silence to audio

* **Command-line flags:**

```text
Options:
  --start FLOAT  Prepend silence in seconds
  --end FLOAT    Append silence in seconds
  --help         Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-pad [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Phaser (`sox-phaser`)

sox: phase sweep phaser

* **Command-line flags:**

```text
Options:
  --speed TEXT      Sweep LFO speed in Hz
  --f-min FLOAT     Minimum sweep frequency in Hz
  --f-max FLOAT     Maximum sweep frequency in Hz
  --feedback FLOAT  Phasing feedback depth
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-phaser [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Repeat (`sox-repeat`)

sox: repeat entire audio file

* **Command-line flags:**

```text
Options:
  --count INTEGER  Number of repetitions
  --help           Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-repeat [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Reverb (`sox-reverb`)

sox: Freeverb room reverb

* **Command-line flags:**

```text
Options:
  --room-size FLOAT  Room size factor (0.0 to 1.0)
  --wet-gain FLOAT   Reverb mix gain (0.0 to 1.0)
  --dry-gain FLOAT   Dry signal mix gain (0.0 to 1.0)
  --help             Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-reverb [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX RIAA Equalization Filter (`sox-riaa`)

sox: RIAA playback EQ filter

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-riaa [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Silence Trim (`sox-silence`)

sox: trim leading/trailing silence

* **Command-line flags:**

```text
Options:
  --threshold FLOAT    Silence threshold in dB
  --silence-sec FLOAT  Frame duration in seconds
  --help               Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-silence [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Sinc Filter (`sox-sinc`)

sox: windowed-sinc FIR filter

* **Command-line flags:**

```text
Options:
  --cutoff-l FLOAT  Lowpass/bandpass lower cutoff frequency in Hz
  --cutoff-h FLOAT  Highpass/bandpass upper cutoff frequency in Hz
  --taps INTEGER    FIR filter taps length
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-sinc [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Speed (`sox-speed`)

sox: varispeed resampling

* **Command-line flags:**

```text
Options:
  --factor FLOAT  Resampling speed multiplier factor
  --help          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-speed [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Tremolo (`sox-tremolo`)

sox: tremolo amplitude modulation

* **Command-line flags:**

```text
Options:
  --speed TEXT  Modulation speed in Hz
  --depth TEXT  Modulation depth in percent (0-100)
  --help        Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-tremolo [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### SoX Trim (`sox-trim`)

sox: crop audio to start time and duration

* **Command-line flags:**

```text
Options:
  --start FLOAT     Trim start time in seconds
  --duration FLOAT  Trim duration in seconds
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af sox-trim [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Spectral Blurring (`af cdp blur`)

Spectral Blurring (time-averaging spectral magnitude bins).

* **Command-line flags:**

```text
Options:
  -b, --blur FLOAT        Blur factor between 0.0 (no blur) and 1.0 (infinite
                          smear)
  -f, --fft-size INTEGER  FFT window size
  -o, --overlap INTEGER   Overlap factor
  --help                  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp blur [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Spectral Combiner (`af cdp combine`)

Spectral Combiner (bin-by-bin combination of two spectra).

* **Command-line flags:**

```text
Options:
  -m, --mode [max|min|interleave|multiply]
                                  Combine mode
  -f, --fft-size INTEGER          FFT size
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp combine [OPTIONS] INPUT_PATH TARGET_PATH OUTPUT_PATH
```
### Spectral Convolution (`convolve`)

Spectral convolution of an input file with a filter soundfile or knots specification.

* **Command-line flags:**

```text
Options:
  -w, --window-type [hamming|vonhann|kaiser|ramp|rectangle|sinc|triangle]
                                  Window type applied to filter impulse
  -b, --brighten                  Apply +6dB/octave high-pass filter to the
                                  filter spectrum
  --normalize / --no-normalize    Normalize output audio
  --knots TEXT                    Cubic-spline knots specification (e.g.
                                  '20:-10,1000:0,20000:6' or path to file)
  --num-taps INTEGER              Number of taps for the generated filter
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af convolve [OPTIONS] INPUT_PATH FILTER_PATH OUTPUT_PATH
```
### Spectral Dynamics (`dynamics`)

Spectral dynamics processing (Gate, Compressor, Expander) per frequency bin.

* **Command-line flags:**

```text
Options:
  -t, --type [gate|expand|compress]
                                  Dynamics process type
  --threshold FLOAT               Threshold level in dB
  -f, --factor FLOAT              Gate reduction factor (dB) or
                                  compress/expand ratio
  --low-band INTEGER              Lower frequency bin boundary
  --high-band INTEGER             Upper frequency bin boundary
  --average                       Use 4-frame averaging for trigger detection
  --group                         Average dynamics gain factors per 1/3 octave
                                  bands
  --relative                      Set threshold relative to the peak bin
                                  amplitude of the frame
  --trigger-file PATH             Path to external trigger audio file
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af dynamics [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Spectral Flow Compressor (`spectral-flow-compressor`)

spectral-flow-compressor processing

* **Command-line flags:**

```text
Options:
  --threshold TEXT    threshold
  --ratio TEXT        ratio
  --viscosity TEXT    viscosity
  --window-size TEXT  window_size
  --hop-size TEXT     hop_size
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af spectral-flow-compressor [OPTIONS] IN_PATH OUT_PATH
```
### Spectral Morphing Filter (`morphfilter`)

Spectral Morphing Filter (FFT filter morphing).

* **Command-line flags:**

```text
Options:
  --filter1-file PATH     Text file containing 1st filter dB response values
  --filter2-file PATH     Text file containing 2nd filter dB response values
  -m, --morph TEXT        Morph index between 0.0 and 1.0 or shape:val
                          envelope
  --depth FLOAT           Filter scale factor (0.0 to 1.0)
  --tilt FLOAT            Spectral tilt in dB
  -f, --fft-size INTEGER  FFT size
  --help                  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af morphfilter [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Spectral Mutation (`mutate`)

Spectral Mutation (morphing) between two sound files.

* **Command-line flags:**

```text
Options:
  -t, --type [isim|lcm|iuim|usim|uuim|lcmiuim|lcmuuim]
                                  Mutation type
  -o, --omega TEXT                Morph index (0.0 = source, 1.0 = target) or
                                  shape:val envelope
  -p, --persistence FLOAT         Persistence index for random mutation tables
                                  (0.0 to 1.0)
  -e, --emphasis FLOAT            Delta emphasis factor (-1.0 to 1.0)
  --absolute                      Enable absolute value thresholding instead
                                  of delta tracking
  --sav FLOAT                     Source absolute threshold value in dB
  --tav FLOAT                     Target absolute threshold value in dB
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mutate [OPTIONS] SOURCE_PATH TARGET_PATH OUTPUT_PATH
```
### Spectral Phase Corrugator (`clouds-corrugator`)

clouds: spectral phase corrugator and amplitude bitcrusher

* **Command-line flags:**

```text
Options:
  --phase-scramble TEXT  Spectral phase scrambling randomization or envelope
  --bit-crush INTEGER    Spectral amplitude quantization depth (0 for bypass)
  --fft-size INTEGER     FFT analysis window size in samples
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af clouds-corrugator [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Spectral Processor (`mammut`)

HyperMammut global FFT spectral transformation algorithm.
Performs a single gigantic FFT of the entire sound, applies spectral operations, and resynthesizes.

* **Command-line flags:**

```text
Options:
  -r, --stretch-ratio FLOAT     Linear spectrum stretch ratio (pitch
                                multiplier)
  -p, --stretch-exponent FLOAT  Non-linear spectrum stretch exponent
  -f, --wobble-freq FLOAT       Wobble modulation cycles across the spectrum
  -a, --wobble-amp FLOAT        Wobble modulation amplitude as fraction of
                                spectrum size
  -s, --bin-shift FLOAT         Constant bin shift offset
  -c, --phase-scale FLOAT       Phase scale factor
  -d, --phase-shift FLOAT       Phase shift offset (radians)
  -n, --phase-random FLOAT      Phase randomization amount (0.0 to 1.0)
  -m, --mirror                  Mirror the spectrum (low/high frequency
                                inversion)
  --mirror-freq FLOAT           C++ style mirror frequency (Hz)
  -b, --swap-blocks INTEGER     Divide spectrum into B blocks and reverse
                                block order
  --blockswap-swaps INTEGER     Number of random block swaps
  --blockswap-size FLOAT        Size of random block swaps (percentage)
  -t, --threshold-db FLOAT      Relative threshold level in dB to zero-out low
                                bins
  --threshold-level FLOAT       C++ absolute threshold level
  --remove-above-threshold      Remove bins above threshold (with --threshold-
                                level)
  --amp-to-phase-mul FLOAT      Amplitude-to-Phase multiplier
  --deriv-amp-mul FLOAT         Derivative Amplitude multiplier
  --filter-lower FLOAT          Filter lower cutoff frequency (Hz)
  --filter-upper FLOAT          Filter upper cutoff frequency (Hz)
  --filter-sharpness FLOAT      Filter sharpness
  --invert-block-size FLOAT     Block-wise inversion block size (percentage)
  --keep-peaks                  Only keep peaks (local maxima)
  --crossover-prob FLOAT        Stochastic channel crossover probability
  --phase-swap                  Swap left and right channel phases
  --gain-multiplier FLOAT       Spectral gain multiplier
  --dobler INTEGER              Analysis duration doubling factor (0 to 4)
  --help                        Show this message and exit.
```

* **Example usage:**

```bash
Usage: af mammut [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Spectral Quantization (`spectral-quantization`)

spectral-quantization processing

* **Command-line flags:**

```text
Options:
  --num-buckets TEXT   num_buckets
  --frame-length TEXT  frame_length
  --hop-length TEXT    hop_length
  --help               Show this message and exit.
```

* **Example usage:**

```bash
Usage: af spectral-quantization [OPTIONS] IN_PATH OUT_PATH
```
### Stereo Rotation (`stereo-rotation`)

stereo-rotation processing

* **Command-line flags:**

```text
Options:
  --angle TEXT  angle
  --help        Show this message and exit.
```

* **Example usage:**

```bash
Usage: af stereo-rotation [OPTIONS] IN_PATH OUT_PATH
```
### Stereo Width (`stereo-width`)

Adjusts the stereo width of an audio file.

* **Command-line flags:**

```text
Options:
  -w, --width TEXT  Stereo width factor (0.0=Mono, 1.0=Original,
                    >1.0=Expanded) or shape:val envelope
  --help            Show this message and exit.
```

* **Example usage:**

```bash
Usage: af stereo-width [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Stereo2Mono (`stereo2mono`)

Converts stereo audio to mono based on chosen extraction mode.

* **Command-line flags:**

```text
Options:
  -m, --mode [l|r|l+r]  Mono extraction mode: L (left), R (right), or L+R
                        (average)
  --help                Show this message and exit.
```

* **Example usage:**

```bash
Usage: af stereo2mono [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Tape Delay (`tape_delay`)

tape-delay: Vintage analog tape delay with wow and flutter speed modulations

* **Command-line flags:**

```text
Options:
  --time-ms FLOAT        Base delay time in milliseconds
  --feedback FLOAT       Feedback percentage [0.0, 99.0]
  --wow-rate FLOAT       Wow slow speed modulation LFO frequency in Hz
  --wow-depth FLOAT      Wow modulation sweep depth in milliseconds
  --flutter-rate FLOAT   Flutter rapid speed modulation frequency in Hz
  --flutter-depth FLOAT  Flutter modulation sweep depth in milliseconds
  --damping FLOAT        HF feedback damping parameter [0.0, 0.9]
  --wet-dry FLOAT        Wet/dry mix balance [0.0, 1.0]
  --normalize            Peak-normalize output to 0 dB
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af tape-delay [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Tape Saturation (`tape-saturation`)

tape-saturation processing

* **Command-line flags:**

```text
Options:
  --sample-rate TEXT   sample_rate
  --drive TEXT         drive
  --warmth TEXT        warmth
  --output-level TEXT  output_level
  --help               Show this message and exit.
```

* **Example usage:**

```bash
Usage: af tape-saturation [OPTIONS] IN_PATH OUT_PATH
```
### Temporal Gravity Warp (`temporal-gravity-warp`)

temporal-gravity-warp processing

* **Command-line flags:**

```text
Options:
  --sample-rate TEXT     sample_rate
  --gravity-factor TEXT  gravity_factor
  --wet-mix TEXT         wet_mix
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af temporal-gravity-warp [OPTIONS] IN_PATH OUT_PATH
```
### Time Reversal (`reverse`)

Reverses the audio file in time.

* **Command-line flags:**

```text
Options:
  --help  Show this message and exit.
```

* **Example usage:**

```bash
Usage: af reverse [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Time Slice (`time-slice`)

time-slice processing

* **Command-line flags:**

```text
Options:
  --window-size TEXT  window_size
  --help              Show this message and exit.
```

* **Example usage:**

```bash
Usage: af time-slice [OPTIONS] IN_PATH OUT_PATH
```
### Topological Dynamics Compressor (`topological-dynamics-compressor`)

topological-dynamics-compressor processing

* **Command-line flags:**

```text
Options:
  --threshold TEXT          threshold
  --ratio TEXT              ratio
  --persistence-scale TEXT  persistence_scale
  --help                    Show this message and exit.
```

* **Example usage:**

```bash
Usage: af topological-dynamics-compressor [OPTIONS] IN_PATH OUT_PATH
```
### Variable Quantizer (`variable-quantizer`)

variable-quantizer processing

* **Command-line flags:**

```text
Options:
  --sample-rate TEXT     sample_rate
  --frame-size TEXT      frame_size
  --hop-size TEXT        hop_size
  --min-quant-bits TEXT  min_quant_bits
  --max-quant-bits TEXT  max_quant_bits
  --help                 Show this message and exit.
```

* **Example usage:**

```bash
Usage: af variable-quantizer [OPTIONS] IN_PATH OUT_PATH
```
### Waveset Distortion (`af cdp distort`)

Waveset Distortion (time-domain zero-crossing interval processing).

* **Command-line flags:**

```text
Options:
  -m, --mode [repeat|omit|reverse|fracture]
                                  Distortion mode
  -n, --factor INTEGER            Integer factor for the selected mode
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af cdp distort [OPTIONS] INPUT_PATH OUTPUT_PATH
```
### Waveshaper (`waveshaper`)

Generic waveshaper distortion with multiple clipping curves.

* **Command-line flags:**

```text
Options:
  -m, --mode [arctan|exp|tanh|cubic|hard]
                                  Waveshaper function
  -d, --drive TEXT                Input drive multiplier or shape:val envelope
  --mix TEXT                      Dry/wet mix 0..1 or shape:val envelope
  --makeup FLOAT                  Makeup gain in dB
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
Usage: af waveshaper [OPTIONS] INPUT_PATH OUTPUT_PATH
```

### Audio Analysis (`analyze`)

Analyzes an audio file for duration, sample rate, channels, dual-mono status, peak/RMS dBFS, estimated BPM (spectral-flux periodicity), and musical key (Krumhansl-Schmuckler chroma profile).

* **Command-line flags:**

```text
Options:
  --json  Emit analysis results as JSON.
  --help  Show this message and exit.
```

* **Example usage:**

```bash
af analyze input.wav
```

### Hybrid Musical Sample Extraction (`extract`)

Identifies and extracts musical loops (periodic beat-aligned), timbral novelty cuts, or steady-state pads using hybrid `numpy`/`scipy` DSP, snaps boundaries to zero-crossings, applies click-free edge fades, and embeds WAV ID3v2.4 metadata and RIFF `smpl` loop chunks.

* **Command-line flags:**

```text
Options:
  --multi-sample                  Extract multiple candidate slices from longer recordings.
  --min-samples INTEGER           Minimum samples to extract.
  --max-samples INTEGER           Maximum samples to extract.
  --min-duration FLOAT            Minimum sample duration (seconds).
  --max-duration FLOAT            Maximum sample duration (seconds).
  --fade-ms FLOAT                 Loop-edge fade length in milliseconds.
  --loop-fade / --no-loop-fade    Apply click-free edge fades to extracted samples.
  --trim-silence / --no-trim-silence
                                  Trim leading/trailing silence on short passthrough files.
  --tag / --no-tag                Embed ID3v2.4 metadata (BPM, key, provenance) in WAV outputs.
  --smpl / --no-smpl              Embed RIFF 'smpl' forward loop chunk in WAV outputs.
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
af extract input.wav output.wav
```

### WAV Metadata & Loop Tagging (`tag`)

Embeds ID3v2.4 `id3 ` RIFF metadata tags (album, date, original quality, source, original file, BPM, key, and optional DSP provenance chain) and a RIFF `smpl` forward loop chunk into a `.wav` file without re-encoding.

* **Command-line flags:**

```text
Options:
  --album TEXT                    Album tag (defaults to parent dir).
  --source TEXT                   Media source label (e.g. file, minidisc, CD).
  --bpm FLOAT                     Explicit BPM tag (overrides auto-detect).
  --key TEXT                      Explicit musical key tag (e.g. Am, C).
  --dsp-chain TEXT                Optional DSP provenance string.
  --auto-analyze / --no-auto-analyze
                                  Auto-detect BPM and key when not provided.
  --smpl / --no-smpl              Embed RIFF 'smpl' forward loop chunk in WAV output.
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
af tag input.wav output.wav --bpm 120 --key Am
```

### Batch Processing (`batch`)

Discovers audio files in a file or directory (optionally recursively), optionally extracts musical sample candidates first, and applies either a predefined DSP chain (`--chain`) or random DSP effects per candidate (`--random`) in parallel with configurable output naming and WAV tagging.

* **Command-line flags:**

```text
Options:
  -o, --output-dir PATH           Directory to write processed batch outputs.  [required]
  -r, --recursive                 Scan input directory recursively.
  --chain TEXT                    Predefined DSP chain string (e.g. 'reverse,pvoc:stretch=1.5') or JSON file.
  --random                        Apply a random DSP effect chain to each candidate file.
  --steps INTEGER                 Fixed number of random steps per file.
  --min-fx INTEGER                Minimum random effects per file.
  --max-fx INTEGER                Maximum random effects per file.
  --seed INTEGER                  Random seed for reproducible batch runs.
  --extract                       Extract candidate samples from each input before applying effects.
  --multi-sample                  Extract multiple samples per input file.
  --min-samples INTEGER           Minimum extracted samples per file.
  --max-samples INTEGER           Maximum extracted samples per file.
  --min-duration FLOAT            Min extracted duration (s).
  --max-duration FLOAT            Max extracted duration (s).
  --naming [descriptive|sequential|source]
                                  Output filename strategy.
  --group-by [none|type|album]    Optional output subdirectory grouping.
  --workers INTEGER               Parallel worker count (0 = auto).
  --max-total-samples INTEGER     Global cap on output samples across the run (0 = unlimited).
  --overwrite                     Overwrite existing output files.
  --dry-run                       Preview planned outputs without processing.
  --tag / --no-tag                Embed ID3v2.4 metadata and DSP chain provenance into WAV outputs.
  --smpl / --no-smpl              Embed RIFF 'smpl' loop chunk into WAV outputs.
  --help                          Show this message and exit.
```

* **Example usage:**

```bash
af batch input.wav -o /tmp/af_batch_example --dry-run --chain reverse
```
