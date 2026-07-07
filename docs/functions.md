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

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Auto Tune (`auto-tune`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Beat Cutter (`clouds-beatcutter`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Binaural Spatializer (`binaural`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Extend (`cdp extend`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Filter (`cdp filter`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Focus (`cdp focus`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Hilite (`cdp hilite`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Morph (`cdp morph`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Pitch (`cdp pitch`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Pvoc (`cdp pvoc`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Repitch (`cdp repitch`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Strange (`cdp strange`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### CDP Stretch (`cdp stretch`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Chebyshev Waveshaper (`chebyshev`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Clouds Diffuser (`clouds-diffuser`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Clouds Reverb (`clouds-reverb`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Comb Splitter (`mammut-combsplit`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Compressor (`compressor`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Crusher (`crusher`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Decimator / Bitcrusher (`decimate`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Dynamics Compander (`compand`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### FDN Reverb (`fdn_reverb`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Feed-Forward Delay (`feedforward`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Fractional Calculus Compressor (`fractional-calculus-compressor`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Fracture File (`fracture`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Frequency Splicer (`frequency-splicer`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Glitch (`glitch`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Granular Delay / Bubbler (`bubbler`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Granular Synthesis (`granular`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Image <-> Sound (`image2sound2image`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Independent Formant Shifter (`af cdp formants`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Lofi (`lofi`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Melt Spectrum (`melt-spectrum`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Mid/Side Matrix Mixer (`matrix`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Modulated Feedback Delay (`delay`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Mono2Stereo (`mono2stereo`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Moog Ladder Filter (`moog_ladder`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Moorer Reverb (`moorer_reverb`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Multiband Distortion (`multiband_distortion`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Multiply (`mammut-multiply`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Negative Audio (`negative-audio`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Offline Texture Generator (`af cdp texture`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Paulstretch (`paulstretch`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Phase Vocoder (`pvoc`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Phase Vocoder Pitch Shifter (`pitchshift`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Pitch Drift (`pitch-drift`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Pitch Flutter (`pitch-flutter`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Pitch-Shifting Delay (`pitchdelay`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Randomized Chunk Recombiner (`recombine`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Real/Imag Splitter (`mammut-split-real-imag`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Resample (`resample`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Ring Modulation (`ringmod`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Sequential File Stitcher (`stitch`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Allpass Filter (`sox-allpass`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Bandpass Filter (`sox-bandpass`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Bandreject Notch Filter (`sox-bandreject`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Biquad Filter (`sox-biquad`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Cascading Echoes (`sox-echoes`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX CD De-emphasis Filter (`sox-deemph`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Chorus (`sox-chorus`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Contrast Enhancement (`sox-contrast`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX DC Offset Shift (`sox-dcshift`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Echo (`sox-echo`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Equalizer (`sox-equalizer`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Fade (`sox-fade`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Flanger (`sox-flanger`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX High-Shelf Treble Filter (`sox-treble`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Highpass Filter (`sox-highpass`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Hilbert Transform (`sox-hilbert`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Low-Shelf Bass Filter (`sox-bass`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Lowpass Filter (`sox-lowpass`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Multiband Compander (`sox-mcompand`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Noise Profiler (`sox-noiseprof`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Noise Reduction (`sox-noisered`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX OOPS (`sox-oops`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Overdrive (`sox-overdrive`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Pad (`sox-pad`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Phaser (`sox-phaser`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Repeat (`sox-repeat`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Reverb (`sox-reverb`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX RIAA Equalization Filter (`sox-riaa`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Silence Trim (`sox-silence`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Sinc Filter (`sox-sinc`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Speed (`sox-speed`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Tremolo (`sox-tremolo`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### SoX Trim (`sox-trim`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Blurring (`af cdp blur`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Combiner (`af cdp combine`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Convolution (`convolve`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Dynamics (`dynamics`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Flow Compressor (`spectral-flow-compressor`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Morphing Filter (`morphfilter`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Mutation (`mutate`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Phase Corrugator (`clouds-corrugator`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Processor (`mammut`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Spectral Quantization (`spectral-quantization`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Stereo Rotation (`stereo-rotation`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Stereo Width (`stereo-width`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Stereo2Mono (`stereo2mono`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Tape Delay (`tape_delay`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Tape Saturation (`tape-saturation`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Temporal Gravity Warp (`temporal-gravity-warp`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Time Reversal (`reverse`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Time Slice (`time-slice`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Topological Dynamics Compressor (`topological-dynamics-compressor`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Variable Quantizer (`variable-quantizer`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Waveset Distortion (`af cdp distort`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
### Waveshaper (`waveshaper`)

* **Command-line flags:**

TODO: Document command-line flags.

* **Example usage:**

TODO: Provide example usage.
