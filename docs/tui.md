# AudioFudge TUI Parameter Guide & Auditory Effects

This document provides a descriptive explanation of each parameter available in the AudioFudge Terminal User Interface (TUI), explaining how adjusting these values affects the resulting sound.

## Amplitude (`amplitude`)
Adjusts the volume/amplitude of an audio file in dB using static values or dynamic parameter envelopes, with optional peak normalization and equal-loudness curve modeling.

*   **gain** (Envelope)
    *   *What it does:* Volume gain adjustment in dB. Supports floats (static dB) or dynamic shape:val envelopes (e.g. `linear_fall:-60.0` to fade out).
    *   *Effect on sound:* Adjusts the volume dynamically over time (e.g. to create fade-ins, fade-outs, or tremolo effects).
*   **normalize** (Checkbox)
    *   *What it does:* If checked, normalizes the peak amplitude of the output audio file to 0dB.
    *   *Effect on sound:* Prevents digital clipping from extreme volume boosts, or maximizes the overall amplitude of a quiet file.
*   **loudness** (Checkbox)
    *   *What it does:* If checked, filters the audio using ISO 226 equal-loudness curve matching the gain change.
    *   *Effect on sound:* Compensates for human hearing sensitivity changes across frequencies at different volumes, preserving tone balance.
*   **ref_level** (Float)
    *   *What it does:* Equal loudness reference level in phons.

---

## AutoFudge (`autofudge`)
Chains multiple randomized DSP effects sequentially with randomized values and time-varying envelopes.

*   **steps** (Integer)
    *   *What it does:* Specifies a fixed number of steps to apply. If set to `0`, a random number of steps between `min_fx` and `max_fx` is selected automatically.
*   **min_fx** (Integer)
    *   *What it does:* Minimum number of algorithms to apply per step or chunk. Default is `1`.
*   **max_fx** (Integer)
    *   *What it does:* Maximum number of algorithms to apply per step or chunk. Default is `4`.
*   **seed** (Integer)
    *   *What it does:* Random seed for reproducibility of random parameters. A random integer is generated automatically each time the page is opened. If set to `0`, a fully non-deterministic run occurs.
*   **fracture** (Boolean)
    *   *What it does:* Enable fracturing mode. If checked, the input file is split into chunks, each chunk is processed by a random number of steps, and then stitched back together.
*   **stitch_mode** (Choice: sequence, arbitrary)
    *   *What it does:* Specifies the chunk ordering when stitching them back together. `sequence` maintains original time order, while `arbitrary` shuffles the chunks for random glitch patterns.
## Beat Cutter (`clouds_beatcutter`)
Subdivides frozen audio segments and loops them with playback speed/scratch position sweeps.

*   **loop_len_ms** (Float)
    *   *What it does:* Total loop segment window length in milliseconds.
*   **slice_count** (Integer)
    *   *What it does:* Number of slices inside the loop window.
*   **speed** (Envelope)
    *   *What it does:* Grain playback speed factor (allows reverse/pitch changes).
*   **reverse** (Boolean)
    *   *What it does:* Play subdivisions backward.
*   **scratch** (Envelope)
    *   *What it does:* Manual scrubbing position sweep factor (0.0 uses normal speed).

---

## Binaural Spatializer (`binaural`)
A 3D spatializer using historic Head-Related Transfer Functions (HRTFs) to place sound sources around the listener's head.

*   **angle** (Float)
    *   *What it does:* The static azimuth angle in degrees (`0` to `360`).
    *   *Effect on sound:* `0` is directly in front, `90` is to the right, `180` is directly behind, and `270` is to the left. The HRTF delays and filters the sound differently for each ear to simulate directional cues.
*   **elevation** (Choice: elevated, ear_level, lowered)
    *   *What it does:* The vertical placement of the sound source.
    *   *Effect on sound:* Adjusts the spectral filtering to simulate sound coming from above (`elevated`), directly inline (`ear_level`), or below (`lowered`).
*   **trajectory** (File)
    *   *What it does:* An optional text file specifying a sequence of angles for dynamic movement.
    *   *Effect on sound:* Causes the sound to fly or pan dynamically around the listener's head according to the angle coordinates.
*   **normalize** (Boolean)
    *   *What it does:* Normalizes output audio to prevent clipping.
    *   *Effect on sound:* Ensures the output is clean and doesn't distort due to the constructive filter buildup.
*   **earwax** (Boolean)
    *   *What it does:* Apply headphone-listening earwax crosstalk correction filter.
    *   *Effect on sound:* Moves the soundstage outside of the listener's head to make headphone listening feel like speaker listening.

---

## CDP Extend (`cdp_extend`)
CDP Extend effect.

* **TUI Parameters:**
  * `mode` (choice): Extension mode. Default `iterate`. Choices: `iterate`, `zigzag`.
  * `factor` (float): Time extension factor. Default `2.0`.
  * `grain_size_ms` (float): Grain size in ms. Default `50.0`.

## CDP Independent Formant Shifter (`cdp_formants`)
Shifts spectral formants independently of pitch using cepstral liftering.

*   **shift** (Float)
    *   *What it does:* Formant shift ratio.
    *   *Effect on sound:* Values `> 1.0` shift formants up, making speech or instruments sound smaller, squeakier, and feminine. Values `< 1.0` shift formants down, making speech sound deep, heavy, and masculine, without altering the musical pitch.
*   **lifter** (Int)
    *   *What it does:* Cepstral lifter coefficient cutoff.
    *   *Effect on sound:* Controls the resolution of the extracted spectral envelope. Too low makes the vocal sound artificial; too high tracks harmonics instead of formants.
*   **fft_size** (Choice)
    *   *What it does:* FFT analysis window size.

---

## CDP Offline Texture Generator (`cdp_texture`)
Creates a dense cloud by scattering grains from a source file into a new file.

*   **density** (Float)
    *   *What it does:* Number of grains per second.
*   **grain_dur** (Float)
    *   *What it does:* Duration of each grain.
*   **dur** (Float)
    *   *What it does:* Total length of output file.
*   **pitch_shift / pitch_var** (Float)
    *   *What it does:* Average pitch transposition and random variation of grains.
*   **pan_var** (Float)
    *   *What it does:* Stereo panning randomness.
    *   *Effect on sound:* Generates complex, moving soundscapes. Ideal for creating crowds, rain, or massive ambient backdrops from a single source hit.

---

## CDP Pitch (`cdp_pitch`)
CDP Pitch effect.

* **TUI Parameters:**
  * `mode` (choice): Pitch mode. Default `transp`. Choices: `transp`.
  * `semitones` (float): Pitch shift in semitones. Default `2.0`.
  * `grain_size_ms` (float): Grain size in ms. Default `30.0`.

## CDP Repitch (`cdp_repitch`)
CDP Repitch effect.

* **TUI Parameters:**
  * `mode` (choice): Repitch mode. Default `quantize`. Choices: `quantize`.
  * `target_hz` (float): Target frequency in Hz. Default `261.63`.

## CDP Spectral Blurring (`cdp_blur`)
Averages spectral magnitudes over time to smear spectral clarity.

*   **blur** (Float)
    *   *What it does:* Smear factor (`0.0` to `1.0`).
    *   *Effect on sound:* At high settings (`> 0.9`), percussion becomes resonating chimes or bells, vocals turn into synth pads, and chords merge into smooth, pad-like washes.
*   **fft_size / overlap** (Choice/Int)
    *   *What it does:* FFT analysis window size and frame overlap factor.

---

## CDP Spectral Combiner (`cdp_combine`)
Combines spectral data from two audio files bin-by-bin.

*   **target_file** (File)
    *   *What it does:* Second file to combine.
*   **mode** (Choice: max, min, interleave, multiply)
    *   *What it does:* Combiner mode.
    *   *Effect on sound:*
        *   `max`: Keeps the loudest frequencies, morphing the two sounds together by selecting dominant parts.
        *   `min`: Keeps the quietest frequencies, isolating shared background hums or noise.
        *   `interleave`: Alternates bins, creating a dense, interleaved frequency-split hybrid.
        *   `multiply`: Cross-synthesis (vocoder effect). Only frequencies present in BOTH sounds will ring out.
*   **fft_size** (Choice)
    *   *What it does:* FFT resolution.

---

## CDP Stretch (`cdp_stretch`)
CDP Stretch effect.

* **TUI Parameters:**
  * `mode` (choice): Stretch mode. Default `time`. Choices: `time`.
  * `stretch_factor` (float): Time stretch multiplier. Default `2.0`.
  * `grain_size_ms` (float): Grain size in ms. Default `50.0`.
## CDP Waveset Distortion (`cdp_distort`)
Splits the audio into zero-crossing segments (wavesets) and distorts their layout in the time domain.

*   **mode** (Choice: repeat, omit, reverse, fracture)
    *   *What it does:* Waveset distortion mode.
    *   *Effect on sound:*
        *   `repeat`: Repeats wavesets $N$ times, slowing down and pitch-shifting segments down while introducing buzzy harmonic resonance.
        *   `omit`: Replaces $N-1$ out of $N$ wavesets with silence, creating a tremolo or gated slicing effect.
        *   `reverse`: Reverses every $N$-th waveset, adding gritty, abrasive digital noise.
        *   `fracture`: Interpolates $N$ times more samples within each waveset, resampling the waveset to compress time.
*   **factor** (Int)
    *   *What it does:* Waveset multiplier factor.

---

## Chebyshev Waveshaper (`chebyshev`)
Distorts audio by passing the signal through Chebyshev polynomials.

*   **harmonics** (Str)
    *   *What it does:* Comma-separated dB values specifying the amplitude of the 1st to 6th overtones (e.g. `0,-12,-20,-60,-60,-60`).
    *   *Effect on sound:*
        *   **Odd harmonics (1st, 3rd, 5th):** Introduce hollow, nasal, square-wave-like clipping (reminiscent of fuzz or woodwinds).
        *   **Even harmonics (2nd, 4th, 6th):** Introduce warm, tube-like asymmetrical saturation.
*   **makeup** (Float)
    *   *What it does:* Adds gain post-waveshaping.

---

## Clouds Corrugator (`clouds_corrugator`)
Spectral phase scrambling, amplitude quantization (bitcrushing), and disintegration.

*   **phase_scramble** (Envelope)
    *   *What it does:* FFT phase scrambling randomization factor (0.0 to 1.0).
*   **bit_crush** (Integer)
    *   *What it does:* Spectral amplitude quantization depth (0 for bypass, 1 to 16).
*   **fft_size** (Choice)
    *   *What it does:* FFT analysis window size in samples. Choices: `512`, `1024`, `2048`, `4096`.

---

## Clouds Diffuser (`clouds_diffuser`)
Cascaded series of prime-scaled all-pass filters to smear and soften audio transients.

*   **size** (Integer)
    *   *What it does:* Number of all-pass stages in series cascade (1 to 8).
*   **coefficient** (Envelope)
    *   *What it does:* All-pass reflection feedback coefficient.
*   **delay_ms** (Envelope)
    *   *What it does:* Base delay time in milliseconds for the first stage.

---

## Clouds Reverb (`clouds_reverb`)
Griesinger/Dattorro plate-class feedback delay network (FDN) diffuser reverb with LFO-modulated delay lines.

*   **room_size** (Envelope)
    *   *What it does:* Feedback loop decay rate (0.0 to 1.0).
*   **damping** (Envelope)
    *   *What it does:* High frequency damping/absorption (0.0 to 1.0).
*   **diffusion** (Envelope)
    *   *What it does:* Allpass filter reflection coefficient (0.0 to 1.0).
*   **lfo_rate** (Float)
    *   *What it does:* Speed multiplier for LFO modulation sweeps.
*   **wet_dry** (Float)
    *   *What it does:* Dry/wet signal balance (0.0 to 1.0).

---

## Comb Splitter (`mammut_combsplit`)
Splits the audio spectrum into multiple files using a comb filter pattern.

*   **block_size** (Int)
    *   *What it does:* Comb block size in bins.
*   **num_files** (Int)
    *   *What it does:* Number of split files to output.

---

## Compressor (`compressor`)
A dynamic range compressor ported from Emmet Hayes' JUCE compressor. Features soft/hard knee curves, threshold, ratio, attack, release, and makeup gain with peak envelope detection.

*   **threshold** (Float)
    *   *What it does:* Threshold level in dB (-60.0 – 0.0).
    *   *Effect on sound:* Sets the level at which compression begins. Signals louder than this threshold will be attenuated.
*   **ratio** (Float)
    *   *What it does:* Compression slope ratio (1.0 – 20.0).
    *   *Effect on sound:* Determines the gain reduction slope above the threshold (e.g., 4:1 reduces every 4 dB over threshold to 1 dB).
*   **attack_ms** (Float)
    *   *What it does:* Attack time in milliseconds.
    *   *Effect on sound:* Controls how fast the compressor responds to signals crossing the threshold.
*   **release_ms** (Float)
    *   *What it does:* Release time in milliseconds.
    *   *Effect on sound:* Controls how fast the compressor stops attenuating after the signal drops below the threshold.
*   **knee_width** (Float)
    *   *What it does:* Soft-knee compression range in dB.
    *   *Effect on sound:* Smooths the transition into compression around the threshold (0.0 is a hard knee, higher values make the transition softer and more transparent).
*   **makeup** (Float)
    *   *What it does:* Makeup gain boost in dB.
    *   *Effect on sound:* Restores the average volume lost from attenuation.
*   **normalize** (Boolean)
    *   *What it does:* Peak-normalise output.

---

## Decimator / Bitcrusher (`decimate`)
A classic digital sample rate and bit-depth reducer (lo-fi effect).

*   **depth** (Float)
    *   *What it does:* Target bit resolution (can be fractional, e.g. `8.2` bits).
    *   *Effect on sound:* Lowering this value adds digital quantization noise, fizz, and crackle. Extreme values (`< 4` bits) reduce the audio to a harsh, gated square-wave buzz.
*   **folds** (Float)
    *   *What it does:* Downsampling exponent ($2^{\text{folds}}$).
    *   *Effect on sound:* Averaging blocks of samples together, reducing the high-frequency cutoff and introducing heavy aliasing distortion (ring modulation tones and clock buzz).

---

## Dynamics Compander (`compand`)
A time-domain compressor, expander, and gate.

*   **ratio** (Float)
    *   *What it does:* Compression/expansion ratio (`< 1.0` is compression; `> 1.0` is expansion).
    *   *Effect on sound:* Compressor ratios (e.g. `0.5`) reduce dynamic range, bringing up quiet details and controlling loud peaks. Expander ratios (e.g. `2.0`) expand dynamic range, making drums punchier and gating background noise.
*   **threshold / attack / release / knee / makeup / detect**
    *   *What it does:* Standard dynamics processor settings.

---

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

Parameters marked **(Envelope)** accept either a static number or a dynamic shape curve using the format `shape:value`. The curve is evaluated over the full duration of the processed file.

**Standard shapes:**

| Shape | Auditory character |
|---|---|
| `none` | Static value — no change over time |
| `linear_rise` | Smoothly increases from silence/zero to the full value |
| `linear_fall` | Smoothly decreases from the full value down to silence/zero |
| `parabolic` | Rises to a peak in the centre and falls back — gives a natural arc |
| `sine` | Single sinusoidal oscillation — one slow, smooth wobble |
| `triangle` | Linear rise then immediate linear fall — a pointed peak |
| `sigmoid` / `smoothstep` / `s_curve` | Gentle S-curve — slow start, fast middle, gentle finish |
| `exponential_decay` / `decay` | Starts at full value and decays rapidly — like a plucked string |
| `exponential_rise` / `rise` | Starts near zero and attacks to full — like a bow attack |
| `logarithmic` | Rapid initial rise then slow approach to ceiling |
| `random` | Random noise in `[0, value]` — unpredictable, chaotic modulation |
| `bounce` | Exponentially damped cosine — like a ball bouncing to a stop |
| `audio_file` | **Uses the amplitude envelope of any audio file as the modulator** |

Append `_inv` to any shape to invert it (e.g. `linear_rise_inv` falls instead of rises).

### audio_file Shape

Select **`audio_file`** from the shape dropdown, then click the **Browse** button in the value row to pick a modulator audio file from the filesystem. The file's amplitude (mono-mixed, peak-normalised) drives the parameter over time.

*   *Effect on sound:* Anything that creates an interesting amplitude shape — a rhythm loop, a sung phrase, a click track — can become a parameter automator. A drum loop used as a filter cutoff modulator will make the filter open and close in rhythm.

---

## FDN Reverb (`fdn_reverb`)
A 12-channel Feedback Delay Network (FDN) algorithmic reverb engine, ported from Radosław's prototype. It uses prime-spaced delay lines, an orthogonal circulant feedback mixing matrix to ensure dense colorless reflections, first-order damping lowpass filters, and an output tonal correction filter.

*   **t60** (Float)
    *   *What it does:* Decay time in seconds to reach -60 dB.
    *   *Effect on sound:* Determines the decay duration of the reverb tail.
*   **damping** (Float)
    *   *What it does:* HF loop damping factor (0.01 – 0.99).
    *   *Effect on sound:* Simulates air and wall absorption of high frequencies in the feedback network.
*   **wet_dry** (Float)
    *   *What it does:* Wet/dry mix balance.
*   **normalize** (Boolean)
    *   *What it does:* Peak-normalise output.

---

## Feed-Forward Delay (`feedforward`)
A pure feed-forward comb filter/delay effect using fast vectorized array indexing. Ideal for slapback, chorusing, and flanging effects when the delay time is swept using envelopes.

*   **delay_ms** (Float Envelope)
    *   *What it does:* The time delay applied to the signal in milliseconds.
    *   *Effect on sound:* Use a `sine` envelope and short times (1-10ms) for flanging, slightly longer (10-30ms) for chorusing, or longer (50-200ms) for classic slapback echo.

*   **wet_dry** (Float Envelope)
    *   *What it does:* Crossfades between the pure dry signal (0.0) and the pure delayed signal (1.0).
    *   *Effect on sound:* A 50% mix (0.5) provides the maximum comb-filtering phase cancellation. 

*   **normalize** (Boolean)
    *   *What it does:* Peak-normalize the output audio.

---


## Fracture File (`fracture`)
Splits an audio file into multiple uniquely named outputs based on length, silence thresholds, or Voice Activity Detection (VAD).

*   **split_by** (Choice: length, threshold, vad)
    *   *What it does:* Splitting mode.
*   **length_ms** (Envelope)
    *   *What it does:* Chunk size in ms, or percentage of total file duration (implicitly when value <= 100.0, or explicitly when ending with `%`, e.g., `0.1` represents `0.1%` and fractures the file into 1000 chunks).
    *   *Effect on sound:* Splitting can follow a time-varying envelope. A `linear_fall` envelope starts with long chunks and ends with extremely short chunks, creating an accelerating micro-stutter sequence when the files are played back in order. Or a fixed percentage can divide the sound into equal subdivisions.
*   **threshold_db** (Float)
    *   *What it does:* Silence threshold in dB (for split_by=threshold) or VAD sensitivity threshold in dB.
    *   *Effect on sound:* Identifies silent gaps or voice active segments to isolate phrases, words, or individual drum hits from a continuous recording.
*   **start_time** (Float)
    *   *What it does:* Start time in seconds to pre-trim the audio before fracturing.
*   **duration** (Float)
    *   *What it does:* Duration in seconds to pre-trim the audio before fracturing (0.0 to go to the end of the file).

---

## Granular Delay / Bubbler (`bubbler`)
Splits feedback repeats into small overlapping grains, randomizing their parameters.

*   **time** (Float)
    *   *What it does:* Delay center time in ms.
*   **density** (Float)
    *   *What it does:* Rate of grain generation.
    *   *Effect on sound:* High density produces a thick, shimmering reverb-like cloud. Low density generates isolated, distinct echo droplets.
*   **grain_size / grain_size_var** (Float)
    *   *What it does:* Average size of grains and random size deviation.
*   **grain_start_var / time_var** (Float)
    *   *What it does:* Grain start variation and center delay time variation.
    *   *Effect on sound:* Adds time-domain jitter, smearing transient clicks and widening the stereo sound field.
*   **reversal** (Float)
    *   *What it does:* Probability of a grain playing backwards (0.0 to 1.0).
    *   *Effect on sound:* Creates reverse delay shapes, adding a dreamy, psychedelic quality.
*   **pitch_shift / pitch_var** (Float)
    *   *What it does:* Average grain pitch transposition and random pitch deviation.
    *   *Effect on sound:* Scatters pitches, transforming a single chord into a shimmering cloud of randomly transposed notes.
*   **feedback / filter_freq / resonance** (Float)
    *   *What it does:* Feedback routing controls.

---

## Granular Synthesis (`granular`)
Construct sound from overlapping micro-grains of audio. This allows for time and pitch manipulation, as well as complex glitch and texture generation.

*   **grain_length_ms** (Float Envelope)
    *   *What it does:* The duration of each micro-grain in milliseconds.
    *   *Effect on sound:* Short grains (<20ms) sound buzzy and robotic. Long grains (>100ms) sound smoother and more like the original audio.

*   **density** (Float Envelope)
    *   *What it does:* The number of grains generated per second.
    *   *Effect on sound:* High density produces overlapping grains and a continuous texture. Low density produces stuttering or granular rain effects.

*   **jitter_ms** (Float Envelope)
    *   *What it does:* Introduces random variation in the read position for each grain.
    *   *Effect on sound:* Low values keep the original rhythm intact. High values smear the temporal structure, creating ambient clouds of sound.

*   **position_distribution** (Choice: uniform / gaussian)
    *   *What it does:* Defines how the jitter is applied. Uniform applies equal chance anywhere within the jitter window. Gaussian focuses most grains near the center.

*   **pitch_range** (Float Envelope)
    *   *What it does:* The maximum random pitch shift applied to each grain, measured in semitones.
    *   *Effect on sound:* Creates chorusing and dissonance. A value of 12.0 means grains randomly pitch shift up or down by up to an octave.

*   **time_stretch** (Float Envelope)
    *   *What it does:* Controls the speed of playback through the file.
    *   *Effect on sound:* 1.0 is normal speed. 2.0 is half speed. 0.5 is double speed. 

*   **reverse_prob** (Float Envelope)
    *   *What it does:* The probability (0.0 to 1.0) that a grain is played backwards.
    *   *Effect on sound:* Adds reversed textures and backwards stutters.

*   **pan_spread** (Float Envelope)
    *   *What it does:* Randomly pans grains across the stereo field (0.0 to 1.0).
    *   *Effect on sound:* Spreads a mono signal into wide stereo ambient clouds.

*   **output_length_s** (Float)
    *   *What it does:* Forces the generated audio to be a specific length in seconds.
    *   *Effect on sound:* Useful for creating infinite textures or drones of an exact duration regardless of time stretch. Set to `0.0` for automatic length calculation based on the input and stretch envelope.

*   **cross_correlation** (Boolean)
    *   *What it does:* Performs a local zero-crossing search to align the phase of overlapping grains.
    *   *Effect on sound:* Can reduce comb filtering and phasing artifacts, particularly on tonal material.

*   **normalize** (Boolean)
    *   *What it does:* Peak-normalize the output audio.

---


## Image <-> Sound (`image2sound2image`)
Converts audio to grayscale images and vice versa.

*   **samplerate** (Int)
    *   *What it does:* Output sample rate when converting image -> sound.
    *   *Effect on sound:* Adjusts the playback speed and scale of synthesized frequencies.

---

## Mid/Side Matrix Mixer (`matrix`)
Converts Left/Right stereo into Mid/Side (sum and difference) or vice versa.

*   **direction** (Choice: lr2ms, ms2lr)
    *   *What it does:* The encoding or decoding routing.
*   **mid_gain / side_gain** (Float)
    *   *What it does:* Level adjust in dB for Mid (mono center) or Side (stereo difference) channels.
    *   *Effect on sound:* Boosting `side_gain` pushes sounds to the extreme left/right edges of the speakers, widening the soundstage. Boosting `mid_gain` centers the mix, highlighting vocals and snare drums.

---
## Modulated Feedback Delay (`delay`)
A delay line with feedback, filters, LFO modulation, and tape-like saturation.

*   **time** (Float)
    *   *What it does:* Base delay time in milliseconds.
*   **feedback** (Float)
    *   *What it does:* The percentage of delayed signal returned to the input.
    *   *Effect on sound:* Settings `> 100%` will self-oscillate, building up volume and driving the soft-clipper into analog-style distortion.
*   **feedback_invert** (Boolean)
    *   *What it does:* Inverts the phase of feedback repeats.
    *   *Effect on sound:* Creates a hollow, flanged comb-filter sound on short delays.
*   **mod_speed / mod_depth / mod_shape** (LFO controls)
    *   *What it does:* Modulates the delay time using an LFO.
    *   *Effect on sound:* Creates lush chorusing or pitch-wobble vibrato on repeats.
*   **env_mod** (Float)
    *   *What it does:* Modulates delay time using the loudness envelope of the input signal.
    *   *Effect on sound:* Causes delay time (and pitch) to bend dramatically on loud hits, stabilizing as the sound decay.
*   **filter_freq / resonance** (Float)
    *   *What it does:* Cutoff and resonance of a lowpass filter placed in the feedback loop.
    *   *Effect on sound:* Simulates old tape delays where each subsequent repeat sounds progressively darker and warmer.
*   **heads** (Choice: 1, 2)
    *   *What it does:* Uses 1 or 2 read heads.
    *   *Effect on sound:* 2-head mode crossfades between heads during delay time changes, preventing digital clicks and glitching.
*   **freeze** (Boolean)
    *   *What it does:* Freezes the delay buffer.
    *   *Effect on sound:* Captures the last few seconds of audio in an infinite loop.

---

## Mono2Stereo (`mono2stereo`)
Duplicates a mono channel to stereo left and right channels.

---

## Moog Ladder Filter (`moog_ladder`)
A 4-pole 24 dB/octave resonant lowpass filter based on five selectable circuit models of the classic
Moog transistor ladder. Both cutoff and resonance accept envelope shapes for automated filter sweeps.

*Source: MoogLadders reference collection by ddiakopoulos (<https://github.com/ddiakopoulos/MoogLadders>).*

*   **cutoff** (Envelope)
    *   *What it does:* The filter cutoff frequency in Hz.
    *   *Effect on sound:* Frequencies above the cutoff are attenuated at −24 dB/octave. Low values
        (100–300 Hz) produce a very dark, muffled tone. High values (8–16 kHz) let most content through.
        Using an envelope shape (e.g. `linear_rise:8000`) creates an automated filter sweep — a classic
        synth sound design technique.

*   **resonance** (Envelope)
    *   *What it does:* The amount of feedback at the cutoff frequency (0.0 – 1.0).
    *   *Effect on sound:* Low values (`< 0.3`) gently emphasise the cutoff region. Around `0.6–0.8` the
        filter begins to add a characteristic nasal, "wah" quality. Values at or above `1.0` cause
        self-oscillation (a pure sine tone at the cutoff frequency) on the `huovilainen` and `improved`
        models.

*   **model** (Choice: krajeski / huovilainen / stilson / musicdsp / improved)
    *   *What it does:* Selects the circuit simulation algorithm.
    *   *Effect on sound:*
        *   **krajeski** (default) – Clean tanh saturation. Smooth, well-behaved.
        *   **huovilainen** – Most physically accurate; includes 2× oversampling and transistor
            thermal modelling. Warm, natural character.
        *   **stilson** – Simpler and faster; uses an asymmetric saturation table. Slightly more
            gritty/gnarly tone.
        *   **musicdsp** – Bilinear transform cascade. Bright and snappy; clips sharply at high
            resonance.
        *   **improved** – D'Angelo & Välimäki 2013 ICASSP model. Most accurate self-oscillation
            behaviour.

*   **drive** (Float)
    *   *What it does:* Input gain before entering the filter.
    *   *Effect on sound:* `1.0` is unity gain. Values above `1.0` push more signal into the
        nonlinear saturation stages, adding harmonic distortion and grit. Values around `4.0–8.0`
        produce heavy clipping/saturation effects even at moderate resonance.

*   **normalize** (Boolean)
    *   *What it does:* Peak-normalise output after processing.
    *   *Effect on sound:* Prevents clipping when high resonance or drive produce large amplitude
        peaks. Does not alter the tonal character.


---

## Moorer Reverb (`moorer_reverb`)
James A. Moorer's classic 1979 resonant algorithmic plate/room reverb, ported from Radosław's prototype. It models the early reflections using a tapped delay line with 6 taps, followed by a late reverb network featuring 6 parallel comb filters with first-order lowpass filters in their feedback loops for damping, and a series output all-pass filter.

*   **room_size** (Float)
    *   *What it does:* Decay rate of late feedback loop (0.1 – 0.99).
    *   *Effect on sound:* Higher values prolong the reverb tail, simulating a larger acoustic space.
*   **damping** (Float)
    *   *What it does:* High-frequency damping absorption factor (0.0 – 0.8).
    *   *Effect on sound:* Simulates wall absorption. Higher values absorb high frequencies faster, producing a darker reverb tail.
*   **wet_dry** (Float)
    *   *What it does:* Wet/dry mix balance.
    *   *Effect on sound:* Balances direct sound vs. processed reverb tail.
*   **width** (Float)
    *   *What it does:* Stereo width scaling factor.
    *   *Effect on sound:* Controls the width of the stereo field for the reverb tail (0.0 is mono, 2.0 is extremely wide).
*   **normalize** (Boolean)
    *   *What it does:* Peak-normalise output.

---

## Multiband Distortion (`multiband_distortion`)
A multiband saturation effect ported from Emmet Hayes' distortion plugin. It splits the incoming audio into Low, Mid, and High frequency bands using Butterworth crossover filters, shapes them with independent drive levels, and recombines the bands.

*   **freq1** (Float)
    *   *What it does:* Low-to-Mid crossover split in Hz.
*   **freq2** (Float)
    *   *What it does:* Mid-to-High crossover split in Hz.
*   **drive_low** (Float)
    *   *What it does:* Drive multiplier for Low band.
*   **drive_mid** (Float)
    *   *What it does:* Drive multiplier for Mid band.
*   **drive_high** (Float)
    *   *What it does:* Drive multiplier for High band.
    *   *Effect on sound:* Higher drive values on specific bands introduce rich, non-linear tanh saturation harmonics specifically to those frequencies, leaving the other bands clean or saturated at a different amount.
*   **wet_dry** (Float)
    *   *What it does:* Wet/dry mix balance.
*   **normalize** (Boolean)
    *   *What it does:* Peak-normalise output.

---

## Multiply (`mammut_multiply`)
Cross-synthesis of two audio files using full-file global FFT operations.

*   **multiply_file** (File)
    *   *What it does:* Second audio file to multiply with.
*   **mode** (Choice)
    *   *What it does:* Combination mode (convolve, correlate, fun, a_b, phase_amp).

---

## Paulstretch (`paulstretch`)
An extreme time-stretching algorithm designed for ambient wash generation.

*   **stretch** (Float)
    *   *What it does:* The stretch factor (e.g., `8.0` for 8x length, `100.0` for 100x length).
    *   *Effect on sound:* Stretches the sound to immense lengths. Because it randomizes the phase spectrum of each window, it completely dissolves sharp attacks into lush, infinite organ-like ambient clouds.
*   **window_size** (Float)
    *   *What it does:* The window length in seconds.
    *   *Effect on sound:* Smaller windows (`0.1s`) retain more local timing and acoustic grit. Larger windows (`1.0s` or more) sound extremely smooth, blending notes together into chord washes.

---

## Phase Vocoder (`pvoc`)
A frequency-domain time-stretching and pitch-shifting algorithm that operates by dividing audio into overlapping FFT frames.

*   **stretch** (Float/Envelope)
    *   *What it does:* The time-stretching factor.
    *   *Effect on sound:* `1.0` is original speed. Values `< 1.0` speed up the audio (time compression). Values `> 1.0` slow it down (time expansion). At extreme settings (`> 4.0`), sounds lose transient punch and dissolve into smooth, smeared, or glassy ambient textures.
*   **shift** (Envelope)
    *   *What it does:* The pitch transposition factor in semitones.
    *   *Effect on sound:* Positive values shift pitch up; negative values shift it down. Unlike time-stretching, this preserves the original file duration. Large transpositions introduce formant shifts (the "chipmunk" or "giant" effect) because spectral envelopes are shifted along with the harmonics.
*   **window_type** (Choice)
    *   *What it does:* The windowing function applied to FFT frames (Hamming, von Hann, Kaiser, Sinc, Ramp, Triangle, Rectangle).
    *   *Effect on sound:* `hamming` and `vonhann` are smooth and natural with low side-lobe leakage. `rectangle` provides no edge smoothing, producing sharp spectral boundaries and a metallic ring. `kaiser` provides high resolution with slight pre-echo. `sinc` is extremely sharp.
*   **fft_size** (Choice: 256, 512, 1024, 2048, 4096, 8096)
    *   *What it does:* The number of samples in each FFT window.
    *   *Effect on sound:*
        *   **Low sizes (256, 512):** High time resolution but low frequency resolution. Transients (clicks, drum hits) remain sharp, but sustained pitches will sound warbly, metallic, or modulated.
        *   **High sizes (2048, 4096):** High frequency resolution but low time resolution. Sustained tones and pads sound clean and pure, but transients are smeared, causing a pre-echo or "wooshing" sound.
*   **overlap** (Choice: 2, 4, 8, 16)
    *   *What it does:* The frame overlap factor (hop size ratio).
    *   *Effect on sound:* Higher values (8 or 16) overlap frames more densely, producing smoother time stretching and fewer phase alignment artifacts (reduced "chorusing"), at the expense of higher CPU load.
*   **phase_locking** (Boolean)
    *   *What it does:* Locks phase relationships between adjacent frequency bins.
    *   *Effect on sound:* When enabled, it significantly reduces the "watery" or "phasey" smearing characteristic of standard phase vocoders, keeping speech and complex mixes sounding crisp and solid.
*   **gate_thresh_db** (Float)
    *   *What it does:* Bins with magnitudes below this threshold (in dB) are gated.
    *   *Effect on sound:* Quiet frequencies are muted. At high values (e.g. `-30dB`), it leaves behind only the loudest spectral peaks for a sparse, chirping, or sparkling texture.
*   **gate_ratio** (Float)
    *   *What it does:* The compression/gating ratio applied to gated bins.
    *   *Effect on sound:* `0.0` silences gated bins entirely. Higher values allow them to bleed through partially, creating a softer noise gating transition.

---

## Phase Vocoder Pitch Shifter (`pitchshift`)
Phase Vocoder-based pitch shifter.

*   **shift** (Envelope)
    *   *What it does:* The pitch shift in semitones.
    *   *Effect on sound:* Shifts pitch while keeping length unchanged. Using envelopes creates custom dynamic pitch sweeps (e.g., dive bombs or rising glissandos).

---

## Pitch-Shifting Delay (`pitchdelay`)
A delay line featuring tape-like pitch shifting on feedback loops.

*   **time** (Float)
    *   *What it does:* Delay time in ms.
*   **shift** (Float)
    *   *What it does:* Pitch shift of feedback loops in semitones.
    *   *Effect on sound:* Feeds the pitch-shifted signal back. A shift of `+5.0` semitones creates ascending fourth intervals on each echo, generating arpeggiated cascades or shimmering textures.
*   **feedback** (Float)
    *   *What it does:* Feedback level.
*   **loop_depth** (Float)
    *   *What it does:* The crossfade window size.
    *   *Effect on sound:* Tweak this to align the crossfade size to the transient rate of your input material.

---

## Randomized Chunk Recombiner (`recombine`)
Slices and shuffles audio blocks randomly.

*   **chunk_size_ms** (Float)
    *   *What it does:* The average slice duration in ms.
    *   *Effect on sound:* Small chunk sizes (`50ms`) create granular, glitchy buzzy textures. Larger chunk sizes (`500ms`) shuffle beats and phrases, ideal for glitch-hop or IDM drum editing.
*   **randomize_size** (Boolean)
    *   *What it does:* Randomizes the size of each slice between 50% and 150% of the target size.
    *   *Effect on sound:* Breaks up the rhythmic rigidity of fixed-size shuffling, making the scrambles sound more organic and chaotic.
*   **seed / size_seed** (Int)
    *   *What it does:* Randomizer seeds.
    *   *Effect on sound:* Allows replicating the exact same shuffle arrangement.

---

## Real/Imag Splitter (`mammut_split_real_imag`)
Splits the spectrum into Real-only and Imaginary-only components and resynthesizes each.

---

## Resample (`resample`)
Resamples the audio file to a new target sample rate (using band-limited interpolation) and/or converts its bit depth.

*   **target_sr** (Int)
    *   *What it does:* The target sample rate in Hz.
    *   *Effect on sound:* Changing the sample rate shifts the sample frequency representation without altering the pitch or speed. Excellent for downsampling files for vintage samplers or matching rates.
*   **bit_depth** (Choice: 8, 16, 24, 32)
    *   *What it does:* The target bit depth (resolution).
    *   *Effect on sound:* Reduces the dynamic range resolution. Choosing `8` bit depth introduces characteristic lo-fi quantization noise/distortion. Choosing `16` or `24` provides standard CD/professional audio quality.

---

## Ring Modulation (`ringmod`)
Multiplies the input audio by a modulator file sample-by-sample.

*   **modulator_file** (File)
    *   *What it does:* The modulating sound file.
*   **window_type** (Choice)
    *   *What it does:* Smoothing window applied to modulator blocks.
    *   *Effect on sound:* Produces classic, inharmonic, metallic robotic sounds. Adjusting the window type alters the sideband leakage, softening or sharpening the modulation transients.

---

## Sequential File Stitcher (`stitch`)
Stitches two audio files together sequentially, converting format mismatches with an optional crossfade.

*   **file_b** (File)
    *   *What it does:* Second file to stitch.
*   **target_sr / target_bit_depth** (Choice)
    *   *What it does:* Resampling specifications.
*   **fade_ms** (Float)
    *   *What it does:* Crossfade duration in milliseconds (0.0 to disable).
*   **fade_type** (Choice)
    *   *What it does:* Crossfade transition shape (`triangular`, `cosine_2`, `cosine_4`).

---

## sox: allpass (`sox_allpass`)
2nd-order allpass filter.

*   **frequency** (Envelope)
    *   *What it does:* Cutoff/center frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Resonance Q factor.

---

## sox: bandpass (`sox_bandpass`)
2nd-order bandpass filter.

*   **frequency** (Envelope)
    *   *What it does:* Center frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Passband width Q factor.

---

## sox: bandreject (`sox_bandreject`)
2nd-order notch/bandreject filter.

*   **frequency** (Envelope)
    *   *What it does:* Center frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Notch width Q factor.

---

## sox: bass (`sox_bass`)
2nd-order low-shelf filter.

*   **gain_db** (Envelope)
    *   *What it does:* Shelf gain boost or cut in dB.
*   **frequency** (Envelope)
    *   *What it does:* Cutoff frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Shelf slope Q factor.

---

## sox: biquad (`sox_biquad`)
Arbitrary 2nd-order biquad filter.

*   **b0 / b1 / b2** (Float)
    *   *What it does:* Numerator filter transfer coefficients.
*   **a0 / a1 / a2** (Float)
    *   *What it does:* Denominator filter transfer coefficients.

---

## sox: chorus (`sox_chorus`)
Lush ensemble chorus generator.

*   **delay_ms** (Float)
    *   *What it does:* Base chorus voice delay in ms.
*   **depth_ms** (Float)
    *   *What it does:* Sweep width in ms.
*   **speed** (Float)
    *   *What it does:* LFO sweep rate in Hz.

---

## sox: contrast (`sox_contrast`)
Dynamic contrast phase shaper.

*   **contrast** (Float)
    *   *What it does:* Contrast factor between 0 and 100.

---

## sox: dcshift (`sox_dcshift`)
DC offset shifter.

*   **shift** (Float)
    *   *What it does:* DC shift offset to add to the audio signal.
*   **limiter_gain** (Float)
    *   *What it does:* Limiter gain to apply on peaks to prevent clipping (0.0 to disable).

---

## sox: deemph (`sox_deemph`)
CD playback de-emphasis equalization.

*No parameters.*

---

## sox: echo (`sox_echo`)
Multi-tap delay lines.

*   **gain_in** (Float)
    *   *What it does:* Input dry gain scaler.
*   **gain_out** (Float)
    *   *What it does:* Output wet gain scaler.
*   **delays** (String)
    *   *What it does:* Comma-separated tap delay times in ms.
*   **decays** (String)
    *   *What it does:* Comma-separated tap decay scaling values.

---

## sox: echoes (`sox_echoes`)
Cascading series echoes.

*   **gain_in** (Float)
    *   *What it does:* Gain level of input.
*   **gain_out** (Float)
    *   *What it does:* Gain level of output.
*   **delays** (String)
    *   *What it does:* Comma-separated list of delay times in ms.
*   **decays** (String)
    *   *What it does:* Comma-separated list of echo decays.

---

## sox: equalizer (`sox_equalizer`)
A 2nd-order peaking equalizer band.

*   **frequency** (Envelope)
    *   *What it does:* Band center frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Bandwidth Q factor.
*   **gain_db** (Envelope)
    *   *What it does:* Band boost or cut level in dB.

---

## sox: fade (`sox_fade`)
Fades volume in or out.

*   **fade_in** (Float)
    *   *What it does:* Duration of fade-in in seconds.
*   **fade_out** (Float)
    *   *What it does:* Duration of fade-out in seconds.
*   **fade_type** (Choice)
    *   *What it does:* Fade slope. Choices: `linear`, `cosine`.

---

## sox: flanger (`sox_flanger`)
Modulated feedback short delay line.

*   **delay_ms** (Float)
    *   *What it does:* Base delay time in ms.
*   **depth_ms** (Float)
    *   *What it does:* Mod sweep width in ms.
*   **speed** (Envelope)
    *   *What it does:* LFO sweep frequency in Hz.
*   **feedback** (Float)
    *   *What it does:* Delay line feedback percent (0.0 to 95.0).

---

## sox: highpass (`sox_highpass`)
A 2nd-order highpass filter.

*   **frequency** (Envelope)
    *   *What it does:* Cutoff frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Resonance filter quality (Q) factor.

---

## sox: hilbert (`sox_hilbert`)
90-degree phase shift Hilbert transform.

*No parameters.*

---

## sox: lowpass (`sox_lowpass`)
A 2nd-order lowpass filter.

*   **frequency** (Envelope)
    *   *What it does:* Cutoff frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Resonance filter quality (Q) factor.

---

## sox: mcompand (`sox_mcompand`)
3-band dynamics compander.

*   **crossover1** (Float)
    *   *What it does:* Low-to-mid band crossover frequency in Hz.
*   **crossover2** (Float)
    *   *What it does:* Mid-to-high band crossover frequency in Hz.
*   **low_ratio / low_thresh** (Float)
    *   *What it does:* Compand ratio and threshold in dB for low band.
*   **mid_ratio / mid_thresh** (Float)
    *   *What it does:* Compand ratio and threshold in dB for mid band.
*   **high_ratio / high_thresh** (Float)
    *   *What it does:* Compand ratio and threshold in dB for high band.

---

## sox: noiseprof (`sox_noiseprof`)
Analyzes noise to compute a profile.

*   **profile_file** (String)
    *   *What it does:* File path where the noise profile JSON should be written.

---

## sox: noisered (`sox_noisered`)
Spectral subtraction noise reduction.

*   **profile_file** (File)
    *   *What it does:* Path to the noise profile JSON file to read.
*   **amount** (Float)
    *   *What it does:* Level of noise reduction (0.0 to 1.0).

---

## sox: oops (`sox_oops`)
Out-of-phase stereo vocal remover.

---

## sox: overdrive (`sox_overdrive`)
Cubic soft-clipping distortion.

*   **gain_db** (Envelope)
    *   *What it does:* Input gain multiplier in dB.
*   **colour** (Envelope)
    *   *What it does:* Odd/even harmonic asymmetry coloration.

---

## sox: pad (`sox_pad`)
Prepends and appends silence.

*   **start** (Float)
    *   *What it does:* Silence duration to prepend in seconds.
*   **end** (Float)
    *   *What it does:* Silence duration to append in seconds.

---

## sox: phaser (`sox_phaser`)
4-stage series allpass sweep phaser.

*   **speed** (Envelope)
    *   *What it does:* LFO sweep speed in Hz.
*   **f_min** (Float)
    *   *What it does:* Lowest sweep frequency bound.
*   **f_max** (Float)
    *   *What it does:* Highest sweep frequency bound.
*   **feedback** (Float)
    *   *What it does:* Phasing allpass network feedback.

---

## sox: repeat (`sox_repeat`)
Repeats the entire file multiple times.

*   **count** (Float)
    *   *What it does:* Number of repeat iterations.

---

## sox: reverb (`sox_reverb`)
Freeverb room acoustics reverberator.

*   **room_size** (Float)
    *   *What it does:* Room dimensions feedback coefficient (0.0 to 1.0).
*   **wet_gain** (Float)
    *   *What it does:* Level of reverberated signal (0.0 to 1.0).
*   **dry_gain** (Float)
    *   *What it does:* Level of dry signal (0.0 to 1.0).

---

## sox: riaa (`sox_riaa`)
RIAA playback vinyl equalization curve.

*No parameters.*

---

## sox: silence (`sox_silence`)
Trims silence/quiet parts from start and end.

*   **threshold** (Float)
    *   *What it does:* Silence threshold in dB.
*   **silence_sec** (Float)
    *   *What it does:* RMS window size in seconds.

---

## sox: sinc (`sox_sinc`)
Windowed-sinc FIR filter.

*   **cutoff_l** (String)
    *   *What it does:* Lower cutoff frequency in Hz.
*   **cutoff_h** (String)
    *   *What it does:* Upper cutoff frequency in Hz.
*   **taps** (Float)
    *   *What it does:* FIR tap length count.

---

## sox: speed (`sox_speed`)
Varispeed speed and pitch changer.

*   **factor** (Float)
    *   *What it does:* Resampling ratio factor.

---

## sox: treble (`sox_treble`)
2nd-order high-shelf filter.

*   **gain_db** (Envelope)
    *   *What it does:* Shelf gain boost or cut in dB.
*   **frequency** (Envelope)
    *   *What it does:* Cutoff frequency in Hz.
*   **q** (Envelope)
    *   *What it does:* Shelf slope Q factor.

---

## sox: tremolo (`sox_tremolo`)
LFO-driven amplitude modulation tremolo.

*   **speed** (Envelope)
    *   *What it does:* Tremolo speed in Hz.
*   **depth** (Envelope)
    *   *What it does:* Modulation depth percentage.

---

## sox: trim (`sox_trim`)
Crops audio in time.

*   **start** (Float)
    *   *What it does:* Start crop time in seconds.
*   **duration** (Float)
    *   *What it does:* Duration to crop in seconds (0.0 for end of file).

---

## Spectral Convolution (`convolve`)
Combines the spectral characteristics of an input file with a filter impulse response.

*   **filter_file** (File)
    *   *What it does:* The sound file serving as the impulse response (IR).
    *   *Effect on sound:* The input sound is "filtered" through the spectrum of the IR. Convolving with a hall reverb file adds realistic space; convolving a vocal with a drum beat prints the rhythmic filter shape of the drums onto the voice.
*   **window_type** (Choice)
    *   *What it does:* Window function applied to the filter impulse response.
    *   *Effect on sound:* Smooth windows like Hamming damp the edges of the IR, leading to a smoother reverb tail. Sharp windows can cause tail flutter.
*   **brighten** (Boolean)
    *   *What it does:* Boosts the high frequencies (+6dB/octave slope) of the IR.
    *   *Effect on sound:* Counteracts the natural high-frequency loss that occurs during convolution, making the output sound crisp, bright, and open rather than dark and muffled.
*   **normalize** (Boolean)
    *   *What it does:* Normalizes the output audio to prevent clipping.
*   **knots** (String)
    *   *What it does:* Cubic spline knots for custom FIR response design.
    *   *Effect on sound:* Lets you shape the target frequency response directly using `freq:gain` pairs without a filter soundfile.
*   **num_taps** (Float)
    *   *What it does:* Number of filter taps for knots filter generation.
    *   *Effect on sound:* Higher values result in sharper frequency cuts, lower values result in smoother curves.

---

## Spectral Dynamics (`dynamics`)
Applies gating, compression, or expansion independently to each individual frequency bin in the spectrum.

*   **type** (Choice: gate, expand, compress)
    *   *What it does:* The dynamics processing mode.
    *   *Effect on sound:*
        *   `gate`: Silences frequencies below the threshold (ideal for surgical noise removal or rhythmic frequency chopping).
        *   `compress`: Attenuates bins exceeding the threshold, flattening the frequency spectrum (sounds dense and saturated).
        *   `expand`: Boosts signals exceeding the threshold, exaggerating differences between loud and quiet frequencies.
*   **threshold** (Float)
    *   *What it does:* The gate/compression threshold level in dB.
*   **factor** (Float)
    *   *What it does:* The gain reduction or ratio multiplier.
*   **low_band / high_band** (Float)
    *   *What it does:* Restricts processing to a specific frequency range.
*   **average** (Boolean)
    *   *What it does:* Averages trigger detection across 4 frames.
    *   *Effect on sound:* Reduces "spectral bubbling" or chirping artifacts caused by bins triggering too rapidly.
*   **group** (Boolean)
    *   *What it does:* Groups frequency bins into 1/3 octave bands.
    *   *Effect on sound:* Processes dynamics in larger bands rather than individual bins, sounding much more musical and natural.
*   **relative** (Boolean)
    *   *What it does:* Evaluates the threshold relative to the loudest peak in the current frame instead of an absolute dB value.
    *   *Effect on sound:* Gating dynamically adapts to the overall loudness of the frame, preserving quiet transients in quiet sections.
*   **trigger_file** (File)
    *   *What it does:* Path to an optional external trigger file to gate/compress the input.
    *   *Effect on sound:* Allows the dynamics of one sound to control the dynamics of another.

---
## Spectral Morphing Filter (`morphfilter`)
Interpolates between two text-defined frequency response curves.

*   **filter1_file / filter2_file** (File)
    *   *What it does:* Paths to response curves.
*   **morph** (Envelope)
    *   *What it does:* Interpolation index (`0.0` to `1.0`).
    *   *Effect on sound:* Morphing index. Setting an envelope sweeps the filter shape over time.
*   **depth** (Float)
    *   *What it does:* Overall filter depth scale.
*   **tilt** (Float)
    *   *What it does:* Tilts the spectrum slope in dB.
    *   *Effect on sound:* Positive tilts make the filter sound bright and thin; negative tilts boost bass frequencies, making the filter sound warm and heavy.
*   **fft_size** (Choice)
    *   *What it does:* FFT window size for filter resolution.

---

## Spectral Mutation (`mutate`)
Splits two sounds into FFT frames and morphs between their spectral details.

*   **target_file** (File)
    *   *What it does:* The destination sound file to morph into.
*   **mutation_type** (Choice)
    *   *What it does:* The morphing mode (e.g. USIM, LCM, LCM-IUIM).
    *   *Effect on sound:* Defines how bins from the source and target are selected or combined. USIM mixes bins uniformly; LCM follows spectral contours, creating moving vocal/synth hybrid sounds.
*   **omega** (Envelope)
    *   *What it does:* The morph balance index (`0.0` to `1.0`).
    *   *Effect on sound:* `0.0` is pure source; `1.0` is pure target; `0.5` is an equal hybrid. Time-varying envelopes (like `linear_rise`) create morphs that shift from one sound to the other over the file's duration.
*   **persistence** (Float)
    *   *What it does:* The probability index for keeping random mutation tables active over time.
    *   *Effect on sound:* Higher values (`> 0.9`) keep the morph stable and fluid. Lower values make the morph fluctuate rapidly, introducing noisy, flickering sidebands.
*   **emphasis** (Float)
    *   *What it does:* Amplification factor applied to spectral peaks.
    *   *Effect on sound:* Positive values emphasize dominant harmonics, making the morphed output sound clear and resonant. Negative values damp peaks, making the sound diffuse and pad-like.
*   **absolute** (Boolean)
    *   *What it does:* Enables absolute threshold comparison instead of delta tracking.
*   **sav / tav** (Float)
    *   *What it does:* Absolute threshold values in dB for the source (`sav`) and target (`tav`) files.
    *   *Effect on sound:* Filters out low-level frequency bins below the threshold prior to morphing.

---

## Spectral Processor (`mammut`)
Performs a single global FFT of the entire audio file, applies operations across the whole spectrum, and resynthesizes.

*   **stretch_ratio** (Float)
    *   *What it does:* Linear spectrum stretch ratio (pitch multiplier).
    *   *Effect on sound:* Pitch-shifts all frequencies linearly (e.g. `2.0` shifts everything up an octave, doubling playback rate).
*   **stretch_exponent** (Float)
    *   *What it does:* Non-linear spectrum stretch exponent.
    *   *Effect on sound:* Warps frequency distribution. Values `> 1.0` stretch higher frequencies more than lower ones, pulling harmonic structures apart and creating metallic, bell-like, inharmonic overtones.
*   **wobble_freq / wobble_amp** (Float)
    *   *What it does:* Modulates bin positions sinusoidally across the spectrum.
    *   *Effect on sound:* Creates warbling, vibrato-like frequency fluctuations across harmonics.
*   **bin_shift** (Float)
    *   *What it does:* Shifts all frequencies up or down by a constant number of bins.
    *   *Effect on sound:* Classic frequency shifting. Overtones are shifted by a constant Hz amount, destroying harmonic relationships and turning melodic sounds into clangorous, bell-like, or metallic chirps.
*   **phase_scale / phase_shift** (Float)
    *   *What it does:* Scales or adds phase offsets.
*   **phase_random** (Float)
    *   *What it does:* Amount of phase randomization.
    *   *Effect on sound:* Introducing randomness turns harmonic, clear tones into diffuse, noisy whispering textures.
*   **mirror** (Boolean)
    *   *What it does:* Inverts the spectrum (lows become highs, highs become lows).
    *   *Effect on sound:* Turns the frequency balance upside down, creating bizarre, sci-fi spectral inversions (bass notes sound like high squeaks, treble sounds like sub-bass hum).
*   **mirror_freq** (Float)
    *   *What it does:* C++ style mirror frequency in Hz.
    *   *Effect on sound:* Mirrors the spectrum around a specific frequency (negating phase).
*   **swap_blocks** (Int)
    *   *What it does:* Divides the spectrum into blocks and shuffles their order.
    *   *Effect on sound:* Shuffles frequency bands, creating chaotic pitch scrambles.
*   **blockswap_swaps / blockswap_size** (Int/Float)
    *   *What it does:* Stochastic block shuffling parameter count and block size percentage.
    *   *Effect on sound:* Performs random swapping of blocks in the spectrum for digital glitch/scrambling effects.
*   **threshold_db** (Float)
    *   *What it does:* Relative magnitude gate.
    *   *Effect on sound:* Trashes low-magnitude frequencies, leaving behind a clean, gated, or synthetic-sounding spectral skeleton.
*   **threshold_level** (Float)
    *   *What it does:* Absolute C++ style amplitude threshold level.
*   **remove_above_threshold** (Boolean)
    *   *What it does:* If checked, removes frequencies *above* the absolute threshold level (gating high-amplitude peaks).
*   **amp_to_phase_mul** (Float)
    *   *What it does:* Amplitude-to-phase multiplier factor.
    *   *Effect on sound:* Modulates phase proportional to amplitude, yielding a metallic, raspy timbre.
*   **deriv_amp_mul** (Float)
    *   *What it does:* Derivative amplitude multiplier factor.
    *   *Effect on sound:* Replaces bin magnitudes with differences between consecutive bins, accentuating spectral changes.
*   **filter_lower / filter_upper / filter_sharpness** (Float)
    *   *What it does:* Exponential notch/reject filter boundaries and sharpness factor.
*   **invert_block_size** (Float)
    *   *What it does:* Percentage of block size for block-wise spectral inversion.
*   **keep_peaks** (Boolean)
    *   *What it does:* If checked, keeps only local maxima (peaks) of the magnitude spectrum.
*   **crossover_prob** (Float)
    *   *What it does:* Stochastic left/right channel crossover swapping probability.
*   **phase_swap** (Boolean)
    *   *What it does:* Swaps phase components between the left and right channels.
*   **gain_multiplier** (Float)
    *   *What it does:* Scales the overall spectrum magnitude.
*   **dobler** (Int)
    *   *What it does:* Zero-padding duration doubling factor (0 to 4) to increase FFT size.

---

## Stereo Width (`stereo_width`)
Adjusts stereo width using Mid/Side processing.

*   **width** (Envelope)
    *   *What it does:* The width scaling factor.
    *   *Effect on sound:* `0.0` is mono; `1.0` is original width; `> 1.0` expands the width. Dynamic envelopes (like `parabolic`) sweep the stereo image wide and narrow.

---

## Stereo2Mono (`stereo2mono`)
Converts stereo to mono.

*   **mode** (Choice: L, R, L+R)
    *   *What it does:* Channel select/mix mode.
    *   *Effect on sound:* `L` or `R` extracts that channel exactly (good if there are different sounds panned left/right). `L+R` blends them, preventing phase cancellation when channels are coherent.

---

## Tape Delay (`tape_delay`)
An analog tape delay emulator ported from Emmet Hayes' JUCE plugins. Tape delays exhibit mechanical motor variations, which are modeled using LFO speed modulations:
* **Wow**: Slow periodic speed drifts (sine wave LFO, `0.5–2.0 Hz`).
* **Flutter**: Rapid random mechanical variations (lowpass-filtered random noise LFO, `10.0–30.0 Hz`).
* Includes feedback and a lowpass damping filter in the feedback loop.

*   **time_ms** (Float)
    *   *What it does:* Base delay time in milliseconds.
*   **feedback** (Float)
    *   *What it does:* Feedback percentage (0.0 – 99.0).
    *   *Effect on sound:* Higher feedback values create longer repeating delay taps.
*   **wow_rate** (Float)
    *   *What it does:* Wow LFO frequency in Hz.
*   **wow_depth** (Float)
    *   *What it does:* Wow sweep depth in milliseconds.
    *   *Effect on sound:* Higher depth values produce more noticeable detuning/pitch modulation.
*   **flutter_rate** (Float)
    *   *What it does:* Flutter frequency in Hz.
*   **flutter_depth** (Float)
    *   *What it does:* Flutter sweep depth in milliseconds.
    *   *Effect on sound:* Introduces rapid, random tape speed/pitch wobbles, giving the echo a classic vintage, slightly broken sound.
*   **damping** (Float)
    *   *What it does:* HF feedback damping (0.0 – 0.9).
    *   *Effect on sound:* Causes delay taps to get progressively darker as they repeat.
*   **wet_dry** (Float)
    *   *What it does:* Wet/dry mix balance.
*   **normalize** (Boolean)
    *   *What it does:* Peak-normalise output.

---

## Time Reversal (`reverse`)
Reverses the audio file in time (plays backwards).

---

## Waveshaper (`waveshaper`)
Applies a non-linear transfer function (soft or hard clipping curve) to the signal. Based on the Hayes Distortion clipping functions.

*   **mode** (Choice: arctan / exp / tanh / cubic / hard)
    *   *What it does:* Selects the clipping curve shape.
    *   *Effect on sound:*
        *   **arctan** (default) – Smooth, gentle saturation with gradually rounded peaks. Good for subtle warmth.
        *   **exp** – Asymmetric exponential curve. Adds a slight DC imbalance for a richer harmonic texture.
        *   **tanh** – The classic analogue-style hyperbolic tangent. Warm, even harmonic saturation reminiscent of tape and tubes.
        *   **cubic** – A polynomial soft limiter. Produces a tight, even saturation without excessive frequency brightening.
        *   **hard** – Abrupt hard clipping. Very bright, buzzy, and aggressive; generates rich odd harmonics.

*   **drive** (Envelope)
    *   *What it does:* Pre-distortion input gain multiplier (can be an envelope like `linear_rise:8.0`).
    *   *Effect on sound:* Higher drive pushes more signal into the non-linear zone. Low values (`1.0`) leave the signal nearly clean. High values (`4.0–16.0`) produce heavy saturation and tonal brightness.

*   **mix** (Envelope)
    *   *What it does:* Wet/dry crossfade between original and distorted signals (`0.0` to `1.0`).
    *   *Effect on sound:* `1.0` is fully distorted. Lower values blend back the clean signal for parallel saturation, preserving transient punch while adding harmonic colour.

*   **makeup_db** (Float)
    *   *What it does:* Post-distortion makeup gain in dB.
    *   *Effect on sound:* Trims or boosts the output level after clipping. Useful to compensate for volume loss from high drive values.

---





### CDP Focus
**DSP Module:** `cdp_focus.py`
**CLI Command:** `af cdp focus`
**Key Bindings:**
- `intensity`: Intensity of the focus.
- `fft_size`: FFT window size.

### CDP Hilite
**DSP Module:** `cdp_hilite.py`
**CLI Command:** `af cdp hilite`
**Key Bindings:**
- `num_tracks`: Number of loudest tracks to retain.
- `fft_size`: FFT window size.

### CDP Phase Vocoder
**DSP Module:** `cdp_pvoc.py`
**CLI Command:** `af cdp pvoc`
**Key Bindings:**
- `lo_bin`: Lowest FFT bin to extract.
- `hi_bin`: Highest FFT bin to extract.
- `fft_size`: FFT window size.

### CDP Strange
**DSP Module:** `cdp_strange.py`
**CLI Command:** `af cdp strange`
**Key Bindings:**
- `mix`: Dry/wet mix.
- `fft_size`: FFT window size.


### CDP Filter
**DSP Module:** `cdp_filter.py`
**CLI Command:** `af cdp filter`
**Key Bindings:**
- `filter_type`: Type of filter.
- `start_hz`: Start frequency.
- `end_hz`: End frequency.
- `fft_size`: FFT window size.

### CDP Morph
**DSP Module:** `cdp_morph.py`
**CLI Command:** `af cdp morph`
**Key Bindings:**
- `in_path2`: Second input audio file.
- `morph_type`: Type of interpolation.
- `fft_size`: FFT window size.
