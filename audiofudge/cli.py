import os
import sys
from pathlib import Path

import click

from . import dsp_modules as cdp
from . import dsp_modules as dsp
from .logger import echo, set_log_file

DSP_RUN_EXCEPTIONS = (ValueError, RuntimeError, OSError)


def _run_dsp(operation_name, func, **kwargs):
    """Run a DSP function with consistent user-facing error handling."""
    verbose = os.environ.get("AUDIOFUDGE_VERBOSE") == "1"
    in_path = kwargs.get("input_path") or kwargs.get("in_path")
    out_path = kwargs.get("output_path") or kwargs.get("out_path")

    if verbose and in_path:
        if Path(in_path).exists():
            echo(f"[Validation] Input file loaded: {in_path}")
        else:
            echo(f"[Validation] Input file missing: {in_path}", err=True)

    try:
        func(**kwargs)
        if verbose and out_path:
            if Path(out_path).exists():
                echo(f"[Validation] Output file created: {out_path}")
            else:
                echo(
                    f"[Validation] Output file not found after processing: {out_path}",
                    err=True,
                )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as exc:
        echo(f"Error during {operation_name}: {exc}", err=True)
        raise SystemExit(1) from exc


@click.group(invoke_without_command=True)
@click.option("--verbose", "-v", is_flag=True, help="Show verbose validation logs.")
@click.option(
    "--log-file",
    type=click.Path(),
    help="Optional path to a log file to write all output to.",
)
@click.pass_context
def cli(ctx, verbose, log_file):
    if log_file:
        set_log_file(log_file)
    """
    AudioFudge DSP Commandline Application.
    Port of historic macOS SoundHack algorithms to Python.
    """
    if verbose:
        os.environ["AUDIOFUDGE_VERBOSE"] = "1"
    if ctx.invoked_subcommand is None:
        from .tui import run_tui

        run_tui()


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--stretch",
    "-s",
    type=click.FloatRange(min=1e-6),
    default=1.0,
    help="Time stretch factor (e.g. 2.0 to double duration)",
)
@click.option(
    "--shift",
    "-p",
    type=str,
    default="0.0",
    help="Pitch shift factor in semitones or shape:val envelope",
)
@click.option(
    "--window-type",
    "-w",
    type=click.Choice(
        ["hamming", "vonhann", "kaiser", "ramp", "rectangle", "sinc", "triangle"],
        case_sensitive=False,
    ),
    default="hamming",
    help="Window type",
)
@click.option(
    "--fft-size",
    "-f",
    type=click.IntRange(min=2),
    default=1024,
    help="FFT size (e.g. 512, 1024, 2048, 4096)",
)
@click.option(
    "--overlap",
    "-o",
    type=click.IntRange(min=1),
    default=4,
    help="Overlap factor (analysis window size / hop size)",
)
@click.option(
    "--phase-locking",
    "-l",
    is_flag=True,
    help="Enable identity-phase-locking across bands",
)
@click.option(
    "--gate-thresh", type=float, default=-100.0, help="Spectral gate threshold in dB"
)
@click.option(
    "--gate-ratio",
    type=click.FloatRange(min=0.0, max=1.0),
    default=0.0,
    help="Spectral gate masking ratio (0.0 to 1.0)",
)
def pvoc(
    input_path,
    output_path,
    stretch,
    shift,
    window_type,
    fft_size,
    overlap,
    phase_locking,
    gate_thresh,
    gate_ratio,
):
    """
    Phase Vocoder processing for time stretching and pitch shifting.
    """
    echo("Processing Phase Vocoder...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Stretch: {stretch}x, Shift: {shift} semitones")
    echo(f"  FFT Size: {fft_size}, Overlap: {overlap}, Window: {window_type}")
    if phase_locking:
        echo("  Phase Locking: Enabled")

    _run_dsp(
        "Phase Vocoder processing",
        dsp.phase_vocoder,
        in_path=input_path,
        out_path=output_path,
        stretch=stretch,
        shift=shift,
        window_type=window_type,
        fft_size=fft_size,
        overlap=overlap,
        phase_locking=phase_locking,
        gate_thresh_db=gate_thresh,
        gate_ratio=gate_ratio,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--angle", "-a", type=float, default=0.0, help="Azimuth angle in degrees (0 to 360)"
)
@click.option(
    "--elevation",
    "-e",
    type=click.Choice(["elevated", "ear_level", "lowered"], case_sensitive=False),
    default="ear_level",
    help="Elevation height",
)
@click.option(
    "--trajectory",
    "-t",
    type=click.Path(exists=True),
    help="Path to text file containing angle trajectory (one angle per line)",
)
@click.option(
    "--normalize/--no-normalize", default=True, help="Normalize the output audio"
)
@click.option(
    "--earwax", is_flag=True, help="Apply earwax headphone crosstalk correction filter"
)
def binaural(input_path, output_path, angle, elevation, trajectory, normalize, earwax):
    """
    Binaural Spatializer using HRTF convolutions.
    """
    echo("Processing Binaural Spatializer...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    if trajectory:
        echo(f"  Trajectory File: {trajectory}")
    else:
        echo(f"  Angle: {angle} degrees")
    echo(f"  Elevation: {elevation}")
    if earwax:
        echo("  Earwax correction: Enabled")

    _run_dsp(
        "Binaural spatialization",
        dsp.binaural,
        in_path=input_path,
        out_path=output_path,
        angle=angle,
        elevation=elevation,
        trajectory_path=trajectory,
        normalize=normalize,
        earwax=earwax,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("filter_path")
@click.argument("output_path", type=click.Path())
@click.option(
    "--window-type",
    "-w",
    type=click.Choice(
        ["hamming", "vonhann", "kaiser", "ramp", "rectangle", "sinc", "triangle"],
        case_sensitive=False,
    ),
    default="rectangle",
    help="Window type applied to filter impulse",
)
@click.option(
    "--brighten",
    "-b",
    is_flag=True,
    help="Apply +6dB/octave high-pass filter to the filter spectrum",
)
@click.option("--normalize/--no-normalize", default=True, help="Normalize output audio")
@click.option(
    "--knots",
    type=str,
    default=None,
    help="Cubic-spline knots specification (e.g. '20:-10,1000:0,20000:6' or path to file)",
)
@click.option(
    "--num-taps", type=int, default=2047, help="Number of taps for the generated filter"
)
def convolve(
    input_path,
    filter_path,
    output_path,
    window_type,
    brighten,
    normalize,
    knots,
    num_taps,
):
    """
    Spectral convolution of an input file with a filter soundfile or knots specification.
    """
    if knots is None and not Path(filter_path).exists():
        echo(f"Error: filter file '{filter_path}' does not exist.", err=True)
        sys.exit(1)

    echo("Processing Spectral Convolution...")
    echo(f"  Input: {input_path}")
    if knots is not None:
        echo(f"  Knots: {knots}")
        echo(f"  Filter Taps: {num_taps}")
    else:
        echo(f"  Filter: {filter_path}")
        echo(f"  Filter Window: {window_type}")
    if brighten:
        echo("  Brighten: Enabled (+6dB/octave high pass)")

    _run_dsp(
        "Convolution",
        dsp.convolve,
        in_path=input_path,
        filter_path=filter_path if knots is None else None,
        out_path=output_path,
        window_type=window_type,
        brighten=brighten,
        normalize=normalize,
        knots=knots,
        num_taps=num_taps,
    )


@cli.command()
@click.argument("source_path", type=click.Path(exists=True))
@click.argument("target_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--type",
    "mutation_type",
    "-t",
    type=click.Choice(
        ["isim", "lcm", "iuim", "usim", "uuim", "lcmiuim", "lcmuuim"],
        case_sensitive=False,
    ),
    default="usim",
    help="Mutation type",
)
@click.option(
    "--omega",
    "-o",
    type=str,
    default="0.5",
    help="Morph index (0.0 = source, 1.0 = target) or shape:val envelope",
)
@click.option(
    "--persistence",
    "-p",
    type=float,
    default=0.9,
    help="Persistence index for random mutation tables (0.0 to 1.0)",
)
@click.option(
    "--emphasis",
    "-e",
    type=float,
    default=0.0,
    help="Delta emphasis factor (-1.0 to 1.0)",
)
@click.option(
    "--absolute",
    is_flag=True,
    help="Enable absolute value thresholding instead of delta tracking",
)
@click.option(
    "--sav", type=float, default=-40.0, help="Source absolute threshold value in dB"
)
@click.option(
    "--tav", type=float, default=-40.0, help="Target absolute threshold value in dB"
)
def mutate(
    source_path,
    target_path,
    output_path,
    mutation_type,
    omega,
    persistence,
    emphasis,
    absolute,
    sav,
    tav,
):
    """
    Spectral Mutation (morphing) between two sound files.
    """
    echo("Processing Spectral Mutation...")
    echo(f"  Source: {source_path}")
    echo(f"  Target: {target_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Mutation Type: {mutation_type.upper()}")
    echo(f"  Omega: {omega}, Persistence: {persistence}")

    _run_dsp(
        "Mutation",
        dsp.mutate,
        source_path=source_path,
        target_path=target_path,
        out_path=output_path,
        mutation_type=mutation_type,
        omega=omega,
        persistence=persistence,
        emphasis=emphasis,
        absolute=absolute,
        sav_db=sav,
        tav_db=tav,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("modulator_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--window-type",
    "-w",
    type=click.Choice(
        ["hamming", "vonhann", "kaiser", "ramp", "rectangle", "sinc", "triangle"],
        case_sensitive=False,
    ),
    default="rectangle",
    help="Smoothing window type",
)
def ringmod(input_path, modulator_path, output_path, window_type):
    """
    Ring modulate an input file with a modulator file.
    """
    echo("Processing Ring Modulation...")
    echo(f"  Input: {input_path}")
    echo(f"  Modulator: {modulator_path}")
    echo(f"  Output: {output_path}")

    _run_dsp(
        "Ring Modulation",
        dsp.ringmod,
        in_path=input_path,
        modulator_path=modulator_path,
        out_path=output_path,
        window_type=window_type,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--type",
    "dyn_type",
    "-t",
    type=click.Choice(["gate", "expand", "compress"], case_sensitive=False),
    default="gate",
    help="Dynamics process type",
)
@click.option("--threshold", type=float, default=-40.0, help="Threshold level in dB")
@click.option(
    "--factor",
    "-f",
    type=float,
    default=0.01,
    help="Gate reduction factor (dB) or compress/expand ratio",
)
@click.option("--low-band", type=int, default=0, help="Lower frequency bin boundary")
@click.option(
    "--high-band", type=int, default=None, help="Upper frequency bin boundary"
)
@click.option(
    "--average", is_flag=True, help="Use 4-frame averaging for trigger detection"
)
@click.option(
    "--group", is_flag=True, help="Average dynamics gain factors per 1/3 octave bands"
)
@click.option(
    "--relative",
    is_flag=True,
    help="Set threshold relative to the peak bin amplitude of the frame",
)
@click.option(
    "--trigger-file",
    type=click.Path(exists=True),
    help="Path to external trigger audio file",
)
def dynamics(
    input_path,
    output_path,
    dyn_type,
    threshold,
    factor,
    low_band,
    high_band,
    average,
    group,
    relative,
    trigger_file,
):
    """
    Spectral dynamics processing (Gate, Compressor, Expander) per frequency bin.
    """
    echo("Processing Spectral Dynamics...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Process Type: {dyn_type.upper()}, Threshold: {threshold} dB")

    _run_dsp(
        "Dynamics processing",
        dsp.dynamics,
        in_path=input_path,
        out_path=output_path,
        dyn_type=dyn_type,
        threshold_db=threshold,
        factor=factor,
        low_band=low_band,
        high_band=high_band,
        average=average,
        group=group,
        relative=relative,
        trigger_path=trigger_file,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--stretch",
    "-s",
    type=click.FloatRange(min=1e-6),
    default=8.0,
    help="Stretch factor (e.g. 50.0 to stretch by 50x)",
)
@click.option(
    "--window-size",
    "-w",
    type=click.FloatRange(min=1e-6),
    default=0.25,
    help="Window size in seconds",
)
def paulstretch(input_path, output_path, stretch, window_size):
    """
    Paul's Extreme Sound Stretch (Paulstretch) algorithm.
    Optimized for extreme time stretching.
    """
    echo("Processing Paulstretch...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Stretch Factor: {stretch}x")
    echo(f"  Window Size: {window_size} seconds")

    _run_dsp(
        "Paulstretch",
        dsp.paulstretch,
        in_path=input_path,
        out_path=output_path,
        stretch=stretch,
        window_size_seconds=window_size,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--harmonics",
    "-g",
    type=str,
    default="0,-60,-60,-60,-60,-60",
    help="Comma-separated dB values for 1st, 2nd, 3rd, 4th, 5th, 7th harmonics",
)
@click.option("--makeup", type=float, default=0.0, help="Makeup gain in dB")
def chebyshev(input_path, output_path, harmonics, makeup):
    """
    Chebyshev Waveshaper (harmonic waveshaping).
    """
    echo("Processing Chebyshev Waveshaper...")
    try:
        harmonics_db = [float(h.strip()) for h in harmonics.split(",")]
        _run_dsp(
            "Chebyshev",
            dsp.chebyshev,
            in_path=input_path,
            out_path=output_path,
            harmonics_db=harmonics_db,
            makeup_db=makeup,
        )
    except ValueError as e:
        echo(f"Error during Chebyshev parameter parsing: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode",
    "-m",
    type=click.Choice(["arctan", "exp", "tanh", "cubic", "hard"]),
    default="arctan",
    help="Waveshaper function",
)
@click.option(
    "--drive",
    "-d",
    type=str,
    default="1.0",
    help="Input drive multiplier or shape:val envelope",
)
@click.option(
    "--mix",
    type=str,
    default="1.0",
    help="Dry/wet mix 0..1 or shape:val envelope",
)
@click.option("--makeup", type=float, default=0.0, help="Makeup gain in dB")
def waveshaper(input_path, output_path, mode, drive, mix, makeup):
    """
    Generic waveshaper distortion with multiple clipping curves.
    """
    echo("Processing Waveshaper...")
    _run_dsp(
        "Waveshaper",
        dsp.waveshaper,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        drive=drive,
        mix=mix,
        makeup_db=makeup,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--depth", "-d", type=float, default=16.0, help="Bit depth (1.0 to 24.0)")
@click.option(
    "--folds", "-f", type=float, default=0.0, help="Downsampling folds (0.0 to 8.0)"
)
def decimate(input_path, output_path, depth, folds):
    """
    Decimator / Bitcrusher (bit reduction and downsampling).
    """
    echo("Processing Decimator...")
    _run_dsp(
        "Decimate",
        dsp.decimate,
        in_path=input_path,
        out_path=output_path,
        depth=depth,
        folds=folds,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--direction",
    "-d",
    type=click.Choice(["lr2ms", "ms2lr"]),
    default="lr2ms",
    help="Conversion direction",
)
@click.option(
    "--mid-gain", type=float, default=0.0, help="Mid channel gain in dB (-12.0 to 12.0)"
)
@click.option(
    "--side-gain",
    type=float,
    default=0.0,
    help="Side channel gain in dB (-12.0 to 12.0)",
)
def matrix(input_path, output_path, direction, mid_gain, side_gain):
    """
    Mid/Side Matrix Mixer (encode L/R to M/S or decode M/S to L/R).
    """
    echo("Processing Matrix Mixer...")
    _run_dsp(
        "Matrix Mixer",
        dsp.matrix_mixer,
        in_path=input_path,
        out_path=output_path,
        direction=direction,
        mid_gain_db=mid_gain,
        side_gain_db=side_gain,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--time", "-t", type=float, default=100.0, help="Delay time in ms (1.0 to 5000.0)"
)
@click.option(
    "--feedback",
    "-f",
    type=float,
    default=50.0,
    help="Feedback percentage (0.0% to 200.0%)",
)
@click.option("--feedback-invert", is_flag=True, help="Invert feedback phase")
@click.option(
    "--mod-speed", type=float, default=0.2, help="LFO speed in Hz (0.01 to 10.0)"
)
@click.option(
    "--mod-depth", type=float, default=0.0, help="LFO depth percentage (0.0% to 100.0%)"
)
@click.option(
    "--mod-shape",
    type=click.Choice(["sine", "triangle", "square", "rampup", "rampdown", "random"]),
    default="sine",
    help="LFO waveform shape",
)
@click.option(
    "--env-mod", type=float, default=0.0, help="Envelope modulation depth (0.0 to 1.0)"
)
@click.option(
    "--filter-freq",
    type=float,
    default=20000.0,
    help="Lowpass filter cutoff frequency in Hz",
)
@click.option(
    "--resonance",
    type=float,
    default=50.0,
    help="Lowpass filter resonance percentage (0.0% to 100.0%)",
)
@click.option(
    "--heads", type=click.Choice(["1", "2"]), default="1", help="Number of read heads"
)
@click.option("--freeze", is_flag=True, help="Freeze the delay buffer")
def delay(
    input_path,
    output_path,
    time,
    feedback,
    feedback_invert,
    mod_speed,
    mod_depth,
    mod_shape,
    env_mod,
    filter_freq,
    resonance,
    heads,
    freeze,
):
    """
    Modulated Feedback Delay (LFO, envelope mod, feedback filter, and soft clipping).
    """
    echo("Processing Modulated Feedback Delay...")
    _run_dsp(
        "Modulated Delay",
        dsp.delay_line,
        in_path=input_path,
        out_path=output_path,
        time_ms=time,
        feedback_pct=feedback,
        feedback_invert=feedback_invert,
        mod_speed=mod_speed,
        mod_depth=mod_depth,
        mod_shape=mod_shape,
        env_mod=env_mod,
        filter_freq=filter_freq,
        resonance_pct=resonance,
        heads=int(heads),
        freeze=freeze,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--time",
    "-t",
    type=float,
    default=300.0,
    help="Delay base time in ms (10.0 to 1000.0)",
)
@click.option(
    "--shift",
    "-s",
    type=float,
    default=0.0,
    help="Pitch shift in semitones (-36.0 to 36.0)",
)
@click.option(
    "--feedback",
    "-f",
    type=float,
    default=50.0,
    help="Feedback percentage (0.0% to 200.0%)",
)
@click.option(
    "--loop-depth",
    type=float,
    default=25.0,
    help="Loop window size percentage (10.0% to 100.0%)",
)
def pitchdelay(input_path, output_path, time, shift, feedback, loop_depth):
    """
    Pitch-Shifting Delay (dual crossfading delay lines).
    """
    echo("Processing Pitch-Shifting Delay...")
    _run_dsp(
        "Pitch Delay",
        dsp.pitch_delay,
        in_path=input_path,
        out_path=output_path,
        time_ms=time,
        shift=shift,
        feedback_pct=feedback,
        loop_depth_pct=loop_depth,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--time", "-t", type=float, default=500.0, help="Base delay time in ms")
@click.option(
    "--density", "-d", type=float, default=0.8, help="Grain density (0.0 to 1.0)"
)
@click.option(
    "--grain-size", type=float, default=0.2, help="Grain size factor (0.0 to 1.0)"
)
@click.option(
    "--grain-size-var",
    type=float,
    default=0.0,
    help="Grain size variation (0.0 to 1.0)",
)
@click.option(
    "--grain-start-var",
    type=float,
    default=0.0,
    help="Grain start variation (0.0 to 1.0)",
)
@click.option("--time-var", type=float, default=0.0, help="Time variation (0.0 to 1.0)")
@click.option(
    "--reversal",
    type=float,
    default=0.0,
    help="Grain reversal probability (0.0 to 1.0)",
)
@click.option("--pitch-shift", type=float, default=0.0, help="Pitch shift in semitones")
@click.option(
    "--pitch-var", type=float, default=0.0, help="Pitch variation in semitones"
)
@click.option(
    "--feedback",
    "-f",
    type=float,
    default=0.0,
    help="Feedback percentage (0.0% to 200.0%)",
)
@click.option(
    "--filter-freq", type=float, default=20000.0, help="Feedback filter frequency in Hz"
)
@click.option(
    "--resonance", type=float, default=50.0, help="Feedback filter resonance percentage"
)
def bubbler(
    input_path,
    output_path,
    time,
    density,
    grain_size,
    grain_size_var,
    grain_start_var,
    time_var,
    reversal,
    pitch_shift,
    pitch_var,
    feedback,
    filter_freq,
    resonance,
):
    """
    Granular Delay / Bubbler (dense randomized granular delay).
    """
    echo("Processing Granular Delay (Bubbler)...")
    try:
        dsp.bubbler(
            in_path=input_path,
            out_path=output_path,
            time_ms=time,
            density=density,
            grain_size=grain_size,
            grain_size_var=grain_size_var,
            grain_start_var=grain_start_var,
            time_var=time_var,
            reversal=reversal,
            pitch_shift=pitch_shift,
            pitch_var=pitch_var,
            feedback_pct=feedback,
            filter_freq=filter_freq,
            resonance_pct=resonance,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Bubbler: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--filter1-file",
    type=click.Path(),
    default=None,
    help="Text file containing 1st filter dB response values",
)
@click.option(
    "--filter2-file",
    type=click.Path(),
    default=None,
    help="Text file containing 2nd filter dB response values",
)
@click.option(
    "--morph",
    "-m",
    type=str,
    default="0.5",
    help="Morph index between 0.0 and 1.0 or shape:val envelope",
)
@click.option(
    "--depth", type=float, default=1.0, help="Filter scale factor (0.0 to 1.0)"
)
@click.option("--tilt", type=float, default=0.0, help="Spectral tilt in dB")
@click.option("--fft-size", "-f", type=int, default=1024, help="FFT size")
def morphfilter(
    input_path, output_path, filter1_file, filter2_file, morph, depth, tilt, fft_size
):
    """
    Spectral Morphing Filter (FFT filter morphing).
    """
    echo("Processing Spectral Morphing Filter...")
    try:
        dsp.morph_filter(
            in_path=input_path,
            out_path=output_path,
            filter1_file=filter1_file,
            filter2_file=filter2_file,
            morph=morph,
            depth=depth,
            tilt=tilt,
            fft_size=fft_size,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Morph Filter: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--ratio",
    "-r",
    type=float,
    default=1.0,
    help="Compression ratio (values < 1.0 compress, > 1.0 expand)",
)
@click.option(
    "--threshold",
    "-t",
    type=float,
    default=-40.0,
    help="Threshold in dB (-96.0 to 0.0)",
)
@click.option(
    "--attack", "-a", type=float, default=20.0, help="Attack time in ms (1.0 to 100.0)"
)
@click.option(
    "--release",
    "-s",
    type=float,
    default=500.0,
    help="Release time in ms (100.0 to 2000.0)",
)
@click.option("--knee", type=float, default=0.0, help="Soft knee width (0.0 to 1.0)")
@click.option("--makeup", type=float, default=0.0, help="Makeup gain in dB")
@click.option(
    "--detect",
    type=click.Choice(["peak", "rms"]),
    default="peak",
    help="Detection mode",
)
def compand(
    input_path, output_path, ratio, threshold, attack, release, knee, makeup, detect
):
    """
    Dynamics Compander (time-domain compressor/expander/gate).
    """
    echo("Processing Dynamics Compander...")
    try:
        dsp.compand(
            in_path=input_path,
            out_path=output_path,
            ratio=ratio,
            threshold_db=threshold,
            attack_ms=attack,
            release_ms=release,
            knee=knee,
            makeup_db=makeup,
            detect=detect,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Dynamics Compander: {e}", err=True)
        sys.exit(1)


@cli.group(name="cdp")
def cdp_group():
    """
    Composers' Desktop Project (CDP) style sound transformation algorithms.
    """


@cdp_group.command(name="distort")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode",
    "-m",
    type=click.Choice(["repeat", "omit", "reverse", "fracture"], case_sensitive=False),
    default="repeat",
    help="Distortion mode",
)
@click.option(
    "--factor", "-n", type=int, default=2, help="Integer factor for the selected mode"
)
def cdp_distort(input_path, output_path, mode, factor):
    """
    Waveset Distortion (time-domain zero-crossing interval processing).
    """
    echo("Processing Waveset Distortion...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Mode: {mode}, Factor: {factor}")
    try:
        cdp.distort(
            in_path=input_path, out_path=output_path, mode=mode.lower(), factor=factor
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Waveset Distortion: {e}", err=True)
        sys.exit(1)


@cdp_group.command(name="blur")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--blur",
    "-b",
    "blur_factor",
    type=float,
    default=0.95,
    help="Blur factor between 0.0 (no blur) and 1.0 (infinite smear)",
)
@click.option("--fft-size", "-f", type=int, default=1024, help="FFT window size")
@click.option("--overlap", "-o", type=int, default=4, help="Overlap factor")
def cdp_blur(input_path, output_path, blur_factor, fft_size, overlap):
    """
    Spectral Blurring (time-averaging spectral magnitude bins).
    """
    echo("Processing Spectral Blurring...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Blur Factor: {blur_factor}")
    echo(f"  FFT Size: {fft_size}, Overlap: {overlap}")
    try:
        cdp.blur(
            in_path=input_path,
            out_path=output_path,
            blur_factor=blur_factor,
            fft_size=fft_size,
            overlap=overlap,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Spectral Blurring: {e}", err=True)
        sys.exit(1)


@cdp_group.command(name="formants")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--shift",
    "-s",
    type=float,
    default=1.0,
    help="Formant shift factor (e.g. 1.5 to shift up, 0.7 to shift down)",
)
@click.option(
    "--lifter",
    "-l",
    "lifter_coeff",
    type=int,
    default=30,
    help="Number of low cepstral coefficients to keep for envelope extraction",
)
@click.option("--fft-size", "-f", type=int, default=2048, help="FFT size")
def cdp_formants(input_path, output_path, shift, lifter_coeff, fft_size):
    """
    Independent Formant Shifter (independent shift of spectral envelope formants).
    """
    echo("Processing Formant Shifting...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Shift: {shift}, Lifter: {lifter_coeff}")
    echo(f"  FFT Size: {fft_size}")
    try:
        cdp.formants(
            in_path=input_path,
            out_path=output_path,
            shift=shift,
            lifter_coeff=lifter_coeff,
            fft_size=fft_size,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Formant Shifting: {e}", err=True)
        sys.exit(1)


@cdp_group.command(name="combine")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("target_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode",
    "-m",
    type=click.Choice(["max", "min", "interleave", "multiply"], case_sensitive=False),
    default="max",
    help="Combine mode",
)
@click.option("--fft-size", "-f", type=int, default=1024, help="FFT size")
def cdp_combine(input_path, target_path, output_path, mode, fft_size):
    """
    Spectral Combiner (bin-by-bin combination of two spectra).
    """
    echo("Processing Spectral Combiner...")
    echo(f"  Input: {input_path}")
    echo(f"  Target: {target_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Mode: {mode}, FFT Size: {fft_size}")
    try:
        cdp.combine(
            in_path=input_path,
            target_path=target_path,
            out_path=output_path,
            mode=mode.lower(),
            fft_size=fft_size,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Spectral Combiner: {e}", err=True)
        sys.exit(1)


@cdp_group.command(name="texture")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--density",
    "-d",
    type=float,
    default=20.0,
    help="Number of grains generated per second",
)
@click.option(
    "--grain-dur",
    "-g",
    type=float,
    default=0.1,
    help="Average grain duration in seconds",
)
@click.option("--dur", type=float, default=5.0, help="Total output duration in seconds")
@click.option(
    "--pitch-shift",
    "-s",
    type=float,
    default=0.0,
    help="Average pitch shift of grains in semitones",
)
@click.option(
    "--pitch-var",
    type=float,
    default=0.0,
    help="Pitch shift random variation in semitones",
)
@click.option(
    "--pan-var", type=float, default=0.5, help="Panning variation (0.0 to 1.0)"
)
def cdp_texture(
    input_path, output_path, density, grain_dur, dur, pitch_shift, pitch_var, pan_var
):
    """
    Offline Texture Generator (granular acoustic cloud scattering).
    """
    echo("Processing Offline Texture Generation...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    echo(f"  Density: {density} grains/sec, Duration: {dur}s")
    echo(
        f"  Grain Duration: {grain_dur}s, Pitch Shift: {pitch_shift} semitones (var: {pitch_var})"
    )
    echo(f"  Panning Variation: {pan_var}")
    try:
        cdp.texture(
            in_path=input_path,
            out_path=output_path,
            density=density,
            grain_dur=grain_dur,
            dur=dur,
            pitch_shift=pitch_shift,
            pitch_var=pitch_var,
            pan_var=pan_var,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Texture Generation: {e}", err=True)
        sys.exit(1)


@cdp_group.command("extend")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode",
    type=click.Choice(["iterate", "zigzag"]),
    default="iterate",
    help="Extension mode.",
)
@click.option("--factor", type=float, default=2.0, help="Time extension factor.")
@click.option("--grain-size-ms", type=float, default=50.0, help="Grain size in ms.")
def cdp_extend(input_path, output_path, mode, factor, grain_size_ms):
    """
    CDP extend: extends the duration of a sound by iterating or zigzagging grains.
    """
    echo("Processing cdp-extend...")
    _run_dsp(
        "cdp-extend",
        cdp.cdp_extend,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        factor=factor,
        grain_size_ms=grain_size_ms,
    )


@cdp_group.command("pitch")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["transp"]), default="transp", help="Pitch mode."
)
@click.option("--semitones", type=float, default=2.0, help="Pitch shift in semitones.")
@click.option("--grain-size-ms", type=float, default=30.0, help="Grain size in ms.")
def cdp_pitch(input_path, output_path, mode, semitones, grain_size_ms):
    """
    CDP pitch: transposes the pitch of the audio using a time-domain granular approach.
    """
    echo("Processing cdp-pitch...")
    _run_dsp(
        "cdp-pitch",
        cdp.cdp_pitch,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        semitones=semitones,
        grain_size_ms=grain_size_ms,
    )


@cdp_group.command("repitch")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["quantize"]), default="quantize", help="Repitch mode."
)
@click.option("--target-hz", type=float, default=261.63, help="Target frequency in Hz.")
def cdp_repitch(input_path, output_path, mode, target_hz):
    """
    CDP repitch: repitches the audio by analyzing zero-crossing wavesets and resampling them.
    """
    echo("Processing cdp-repitch...")
    _run_dsp(
        "cdp-repitch",
        cdp.cdp_repitch,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        target_hz=target_hz,
    )


@cdp_group.command("stretch")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["time"]), default="time", help="Stretch mode."
)
@click.option(
    "--stretch-factor", type=float, default=2.0, help="Time stretch multiplier."
)
@click.option("--grain-size-ms", type=float, default=50.0, help="Grain size in ms.")
def cdp_stretch(input_path, output_path, mode, stretch_factor, grain_size_ms):
    """
    CDP stretch: stretches the audio in the time domain using granular synthesis.
    """
    echo("Processing cdp-stretch...")
    _run_dsp(
        "cdp-stretch",
        cdp.cdp_stretch,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        stretch_factor=stretch_factor,
        grain_size_ms=grain_size_ms,
    )


@cdp_group.command("focus")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["focus"]), default="focus", help="Focus mode."
)
@click.option("--intensity", type=float, default=2.0, help="Intensity of the focus.")
@click.option("--fft-size", type=int, default=1024, help="FFT size.")
def cdp_focus(input_path, output_path, mode, intensity, fft_size):
    """
    CDP focus: increases the magnitude of dominant spectral peaks while suppressing weaker bins.
    """
    echo("Processing cdp-focus...")
    _run_dsp(
        "cdp-focus",
        cdp.cdp_focus,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        intensity=intensity,
        fft_size=fft_size,
    )


@cdp_group.command("hilite")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["trace"]), default="trace", help="Hilite mode."
)
@click.option("--num-tracks", type=int, default=10, help="Number of tracks to keep.")
@click.option("--fft-size", type=int, default=2048, help="FFT size.")
def cdp_hilite(input_path, output_path, mode, num_tracks, fft_size):
    """
    CDP hilite: analyzes the spectrum and leaves only a specific number of the loudest frequency tracks.
    """
    echo("Processing cdp-hilite...")
    _run_dsp(
        "cdp-hilite",
        cdp.cdp_hilite,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        num_tracks=num_tracks,
        fft_size=fft_size,
    )


@cdp_group.command("pvoc")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["extract"]), default="extract", help="PV mode."
)
@click.option("--lo-bin", type=int, default=10, help="Lowest bin.")
@click.option("--hi-bin", type=int, default=100, help="Highest bin.")
@click.option("--fft-size", type=int, default=2048, help="FFT size.")
def cdp_pvoc(input_path, output_path, mode, lo_bin, hi_bin, fft_size):
    """
    CDP pvoc: acts as a spectral extractor or brick-wall FFT bandpass.
    """
    echo("Processing cdp-pvoc...")
    _run_dsp(
        "cdp-pvoc",
        cdp.cdp_pvoc,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        lo_bin=lo_bin,
        hi_bin=hi_bin,
        fft_size=fft_size,
    )


@cdp_group.command("strange")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode", type=click.Choice(["invert"]), default="invert", help="Strange mode."
)
@click.option("--mix", type=float, default=1.0, help="Dry/wet mix.")
@click.option("--fft-size", type=int, default=2048, help="FFT size.")
def cdp_strange(input_path, output_path, mode, mix, fft_size):
    """
    CDP strange: strange spectral operations like spectral inversion.
    """
    echo("Processing cdp-strange...")
    _run_dsp(
        "cdp-strange",
        cdp.cdp_strange,
        in_path=input_path,
        out_path=output_path,
        mode=mode,
        mix=mix,
        fft_size=fft_size,
    )


@cdp_group.command("filter")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--filter-type",
    type=click.Choice(["bandpass", "notch"]),
    default="bandpass",
    help="Filter type.",
)
@click.option("--start-hz", type=float, default=200.0, help="Start frequency in Hz.")
@click.option("--end-hz", type=float, default=2000.0, help="End frequency in Hz.")
@click.option("--fft-size", type=int, default=2048, help="FFT size.")
def cdp_filter(input_path, output_path, filter_type, start_hz, end_hz, fft_size):
    """
    CDP filter: sweeping spectral filter.
    """
    echo("Processing cdp-filter...")
    _run_dsp(
        "cdp-filter",
        cdp.cdp_filter,
        in_path=input_path,
        out_path=output_path,
        filter_type=filter_type,
        start_hz=start_hz,
        end_hz=end_hz,
        fft_size=fft_size,
    )


@cdp_group.command("morph")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("input_path2", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--morph-type",
    type=click.Choice(["linear", "exponential"]),
    default="linear",
    help="Morph type.",
)
@click.option("--fft-size", type=int, default=2048, help="FFT size.")
def cdp_morph(input_path, input_path2, output_path, morph_type, fft_size):
    """
    CDP morph: morphs one sound into another.
    """
    echo("Processing cdp-morph...")
    _run_dsp(
        "cdp-morph",
        cdp.cdp_morph,
        in_path=input_path,
        in_path2=input_path2,
        out_path=output_path,
        morph_type=morph_type,
        fft_size=fft_size,
    )


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--stretch-ratio",
    "-r",
    type=float,
    default=1.0,
    help="Linear spectrum stretch ratio (pitch multiplier)",
)
@click.option(
    "--stretch-exponent",
    "-p",
    type=float,
    default=1.0,
    help="Non-linear spectrum stretch exponent",
)
@click.option(
    "--wobble-freq",
    "-f",
    type=float,
    default=0.0,
    help="Wobble modulation cycles across the spectrum",
)
@click.option(
    "--wobble-amp",
    "-a",
    type=float,
    default=0.0,
    help="Wobble modulation amplitude as fraction of spectrum size",
)
@click.option(
    "--bin-shift", "-s", type=float, default=0.0, help="Constant bin shift offset"
)
@click.option("--phase-scale", "-c", type=float, default=1.0, help="Phase scale factor")
@click.option(
    "--phase-shift", "-d", type=float, default=0.0, help="Phase shift offset (radians)"
)
@click.option(
    "--phase-random",
    "-n",
    type=float,
    default=0.0,
    help="Phase randomization amount (0.0 to 1.0)",
)
@click.option(
    "--mirror",
    "-m",
    is_flag=True,
    default=False,
    help="Mirror the spectrum (low/high frequency inversion)",
)
@click.option(
    "--mirror-freq", type=float, default=0.0, help="C++ style mirror frequency (Hz)"
)
@click.option(
    "--swap-blocks",
    "-b",
    type=int,
    default=0,
    help="Divide spectrum into B blocks and reverse block order",
)
@click.option(
    "--blockswap-swaps", type=int, default=0, help="Number of random block swaps"
)
@click.option(
    "--blockswap-size",
    type=float,
    default=0.0,
    help="Size of random block swaps (percentage)",
)
@click.option(
    "--threshold-db",
    "-t",
    type=float,
    default=-120.0,
    help="Relative threshold level in dB to zero-out low bins",
)
@click.option(
    "--threshold-level", type=float, default=0.0, help="C++ absolute threshold level"
)
@click.option(
    "--remove-above-threshold",
    is_flag=True,
    default=False,
    help="Remove bins above threshold (with --threshold-level)",
)
@click.option(
    "--amp-to-phase-mul", type=float, default=0.0, help="Amplitude-to-Phase multiplier"
)
@click.option(
    "--deriv-amp-mul", type=float, default=0.0, help="Derivative Amplitude multiplier"
)
@click.option(
    "--filter-lower", type=float, default=0.0, help="Filter lower cutoff frequency (Hz)"
)
@click.option(
    "--filter-upper", type=float, default=0.0, help="Filter upper cutoff frequency (Hz)"
)
@click.option("--filter-sharpness", type=float, default=10.0, help="Filter sharpness")
@click.option(
    "--invert-block-size",
    type=float,
    default=0.0,
    help="Block-wise inversion block size (percentage)",
)
@click.option(
    "--keep-peaks", is_flag=True, default=False, help="Only keep peaks (local maxima)"
)
@click.option(
    "--crossover-prob",
    type=float,
    default=0.0,
    help="Stochastic channel crossover probability",
)
@click.option(
    "--phase-swap",
    is_flag=True,
    default=False,
    help="Swap left and right channel phases",
)
@click.option(
    "--gain-multiplier", type=float, default=1.0, help="Spectral gain multiplier"
)
@click.option(
    "--dobler", type=int, default=0, help="Analysis duration doubling factor (0 to 4)"
)
def mammut(
    input_path,
    output_path,
    stretch_ratio,
    stretch_exponent,
    wobble_freq,
    wobble_amp,
    bin_shift,
    phase_scale,
    phase_shift,
    phase_random,
    mirror,
    mirror_freq,
    swap_blocks,
    blockswap_swaps,
    blockswap_size,
    threshold_db,
    threshold_level,
    remove_above_threshold,
    amp_to_phase_mul,
    deriv_amp_mul,
    filter_lower,
    filter_upper,
    filter_sharpness,
    invert_block_size,
    keep_peaks,
    crossover_prob,
    phase_swap,
    gain_multiplier,
    dobler,
):
    """
    HyperMammut global FFT spectral transformation algorithm.
    Performs a single gigantic FFT of the entire sound, applies spectral operations, and resynthesizes.
    """
    echo("Processing HyperMammut Spectral Transformation...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    if stretch_ratio != 1.0 or stretch_exponent != 1.0:
        echo(
            f"  Linear Stretch Ratio: {stretch_ratio}x, Non-linear Exponent: {stretch_exponent}"
        )
    if wobble_amp > 0.0 and wobble_freq > 0.0:
        echo(f"  Wobble: Freq={wobble_freq}, Amp={wobble_amp}")
    if bin_shift != 0.0:
        echo(f"  Bin Shift: {bin_shift}")
    if phase_scale != 1.0 or phase_shift != 0.0 or phase_random > 0.0:
        echo(
            f"  Phase: Scale={phase_scale}, Shift={phase_shift}, Random={phase_random}"
        )
    if mirror or mirror_freq > 0.0:
        echo(
            f"  Mirroring enabled (Freq: {mirror_freq} Hz)"
            if mirror_freq > 0.0
            else "  Mirroring enabled"
        )
    if blockswap_swaps > 0 and blockswap_size > 0.0:
        echo(
            f"  Stochastic Block Swapping: {blockswap_swaps} swaps of size {blockswap_size}%"
        )
    elif swap_blocks > 1:
        echo(f"  Block Swapping: {swap_blocks} blocks")
    if threshold_level > 0.0:
        echo(
            f"  Absolute Threshold: Level={threshold_level}, Keep={'Below' if remove_above_threshold else 'Above'}"
        )
    elif threshold_db > -120.0:
        echo(f"  Threshold: {threshold_db} dB")
    if amp_to_phase_mul != 0.0:
        echo(f"  Amplitude to Phase: Mul={amp_to_phase_mul}")
    if deriv_amp_mul != 0.0:
        echo(f"  Derivative Amplitude: Mul={deriv_amp_mul}")
    if filter_lower > 0.0 or filter_upper > 0.0:
        echo(
            f"  Filter: Lower={filter_lower} Hz, Upper={filter_upper} Hz, Sharpness={filter_sharpness}"
        )
    if invert_block_size > 0.0:
        echo(f"  Invert Block Size: {invert_block_size}%")
    if keep_peaks:
        echo("  Keep Peaks enabled")
    if crossover_prob > 0.0:
        echo(f"  Crossover Probability: {crossover_prob}")
    if phase_swap:
        echo("  Stereo Phase Swap enabled")
    if gain_multiplier != 1.0:
        echo(f"  Gain: {gain_multiplier}x")
    if dobler > 0:
        echo(f"  Duration Doubling (dobler): {dobler}")

    try:
        dsp.mammut(
            in_path=input_path,
            out_path=output_path,
            stretch_ratio=stretch_ratio,
            stretch_exponent=stretch_exponent,
            wobble_freq=wobble_freq,
            wobble_amp=wobble_amp,
            bin_shift=bin_shift,
            phase_scale=phase_scale,
            phase_shift=phase_shift,
            phase_random=phase_random,
            mirror=mirror,
            mirror_freq=mirror_freq,
            swap_blocks=swap_blocks,
            blockswap_swaps=blockswap_swaps,
            blockswap_size=blockswap_size,
            threshold_db=threshold_db,
            threshold_level=threshold_level,
            remove_above_threshold=remove_above_threshold,
            amp_to_phase_mul=amp_to_phase_mul,
            deriv_amp_mul=deriv_amp_mul,
            filter_lower=filter_lower,
            filter_upper=filter_upper,
            filter_sharpness=filter_sharpness,
            invert_block_size=invert_block_size,
            keep_peaks=keep_peaks,
            crossover_prob=crossover_prob,
            phase_swap=phase_swap,
            gain_multiplier=gain_multiplier,
            dobler=dobler,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during HyperMammut processing: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "--block-size", "-b", type=int, default=99, help="Comb filter block size in bins"
)
@click.option(
    "--num-files",
    "-n",
    type=int,
    default=10,
    help="Number of split output files to generate",
)
def mammut_combsplit(input_path, block_size, num_files):
    """
    HyperMammut Comb Splitter.
    Splits the FFT spectrum of the input file into multiple files
    using a comb pattern based on block-size.
    """
    echo(f"Processing HyperMammut Comb Splitter on {input_path}...")
    try:
        dsp.mammut_combsplit(input_path, block_size=block_size, num_files=num_files)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Comb Splitter processing: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
def mammut_split_real_imag(input_path):
    """
    HyperMammut Real/Imaginary Splitter.
    Splits the FFT spectrum of the input file into Real-only and Imaginary-only
    components and resynthesizes each to a separate file.
    """
    echo(f"Processing HyperMammut Real/Imaginary Splitter on {input_path}...")
    try:
        dsp.mammut_split_real_imag(input_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Real/Imaginary Splitter processing: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("multiply_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode",
    "-m",
    type=click.Choice(["convolve", "correlate", "fun", "a_b", "phase_amp"]),
    default="convolve",
    help="Multiplication mode",
)
def mammut_multiply(input_path, multiply_path, output_path, mode):
    """
    HyperMammut Load and Multiply (Cross-Synthesis).
    Combines the spectrum of the loaded audio file with a second sound file in the spectral domain.
    """
    echo(f"Processing HyperMammut Multiply/Cross-Synthesis ({mode})...")
    try:
        dsp.mammut_multiply(input_path, multiply_path, output_path, mode=mode)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during Multiply/Cross-Synthesis: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--samplerate",
    "-sr",
    type=int,
    default=44100,
    help="Sample rate for output sound (when converting image -> sound)",
)
def image2sound2image(input_path, output_path, samplerate):
    """
    HyperMammut Image-to-Sound and Sound-to-Image converter.
    If the input is an audio file, it converts it to a grayscale image.
    If the input is an image file, it converts it to a WAV audio file.
    """
    echo("Processing HyperMammut Image/Sound conversion...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.image2sound2image(input_path, output_path, samplerate)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during conversion: {e}", err=True)
        sys.exit(1)


@cli.command(name="resample")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--target-sr", "-sr", type=int, default=44100, help="Target sample rate (Hz)"
)
@click.option(
    "--bit-depth",
    "-bd",
    type=click.Choice(["8", "16", "24", "32"]),
    default=None,
    help="Target bit depth (bits) (optional)",
)
def resample(input_path, output_path, target_sr, bit_depth):
    """
    Resamples the audio file to a new target sample rate and/or converts its bit depth.
    """
    bd_val = int(bit_depth) if bit_depth is not None else None
    echo(f"Resampling audio to {target_sr} Hz (bit-depth: {bit_depth})...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.resample(input_path, output_path, target_sr, bd_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during resampling: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
def reverse(input_path, output_path):
    """
    Reverses the audio file in time.
    """
    echo("Reversing audio...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.reverse(input_path, output_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during reverse: {e}", err=True)
        sys.exit(1)


@cli.command(name="stereo2mono")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--mode",
    "-m",
    type=click.Choice(["L", "R", "L+R"], case_sensitive=False),
    default="L+R",
    help="Mono extraction mode: L (left), R (right), or L+R (average)",
)
def stereo2mono(input_path, output_path, mode):
    """
    Converts stereo audio to mono based on chosen extraction mode.
    """
    echo(f"Converting stereo to mono (mode: {mode})...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.stereo2mono(input_path, output_path, mode)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during stereo2mono: {e}", err=True)
        sys.exit(1)


@cli.command(name="stereo-width")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--width",
    "-w",
    type=str,
    default="1.0",
    help="Stereo width factor (0.0=Mono, 1.0=Original, >1.0=Expanded) or shape:val envelope",
)
def stereo_width(input_path, output_path, width):
    """
    Adjusts the stereo width of an audio file.
    """
    echo(f"Adjusting stereo width to {width}...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.stereo_width(input_path, output_path, width)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during stereo width adjustment: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--shift",
    "-s",
    type=str,
    default="0.0",
    help="Pitch shift in semitones or shape:val envelope",
)
def pitchshift(input_path, output_path, shift):
    """
    Shifts the pitch of the audio file in semitones while preserving duration.
    """
    echo(f"Shifting pitch by {shift} semitones...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.pitchshift(input_path, output_path, shift)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during pitch shifting: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--chunk-size", "-c", type=float, default=500.0, help="Chunk size in milliseconds"
)
@click.option(
    "--seed", type=int, default=None, help="Random seed for reproducible shuffling"
)
@click.option(
    "--randomize-size",
    is_flag=True,
    help="Randomize size of each chunk between 50% and 150% of the chunk-size",
)
@click.option(
    "--size-seed",
    type=int,
    default=None,
    help="Random seed for reproducible size randomization",
)
def recombine(input_path, output_path, chunk_size, seed, randomize_size, size_seed):
    """
    Splits the audio into chunks and recombines them in a random permutation.
    """
    echo(
        f"Recombining audio in random chunks (size: {chunk_size} ms, randomize size: {randomize_size})..."
    )
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    try:
        dsp.recombine(
            input_path, output_path, chunk_size, seed, randomize_size, size_seed
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during recombination: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path_a", type=click.Path(exists=True))
@click.argument("input_path_b", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--target-sr", type=int, default=None, help="Target sample rate in Hz (optional)"
)
@click.option(
    "--bit-depth",
    type=click.Choice(["8", "16", "24", "32"]),
    default=None,
    help="Target bit depth (optional)",
)
@click.option(
    "--fade",
    "fade_ms",
    type=float,
    default=0.0,
    help="Crossfade duration in milliseconds (0.0 for none)",
)
@click.option(
    "--fade-type",
    type=click.Choice(["triangular", "cosine_2", "cosine_4"]),
    default="cosine_2",
    help="Fade-in/out shape (triangular, cosine_2, cosine_4)",
)
def stitch(
    input_path_a, input_path_b, output_path, target_sr, bit_depth, fade_ms, fade_type
):
    """
    Stitches two audio files together sequentially.
    """
    bd_val = int(bit_depth) if bit_depth is not None else None
    echo("Stitching audio files sequentially...")
    echo(f"  Input A: {input_path_a}")
    echo(f"  Input B: {input_path_b}")
    echo(f"  Output: {output_path}")
    try:
        dsp.stitch(
            input_path_a,
            input_path_b,
            output_path,
            target_sr,
            bd_val,
            fade_ms,
            fade_type,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during stitching: {e}", err=True)
        sys.exit(1)


@cli.command(name="fracture")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--split-by",
    type=click.Choice(["length", "threshold", "vad"]),
    default="length",
    help="Split mode: by fixed length, silence threshold, or Voice Activity Detection (VAD)",
)
@click.option(
    "--length",
    "length_ms",
    type=str,
    default="1000.0",
    help="Chunk length in milliseconds or shape:val envelope (for split-by=length)",
)
@click.option(
    "--percent/--ms",
    "percent",
    default=False,
    help="Interpret --length as a percentage of input duration when split-by=length",
)
@click.option(
    "--threshold",
    "threshold_db",
    type=float,
    default=-40.0,
    help="Silence or VAD threshold in dB",
)
@click.option(
    "--start",
    "start_time",
    type=float,
    default=0.0,
    help="Start time in seconds to pre-trim the audio",
)
@click.option(
    "--duration",
    type=float,
    default=None,
    help="Duration in seconds to pre-trim the audio",
)
def fracture(
    input_path,
    output_path,
    split_by,
    length_ms,
    percent,
    threshold_db,
    start_time,
    duration,
):
    """
    Splits an audio file into multiple uniquely named padded outputs.
    """
    echo(f"Fracturing audio file (split-by: {split_by})...")
    echo(f"  Input: {input_path}")
    echo(f"  Output Base: {output_path}")
    if start_time > 0.0 or duration is not None:
        echo(f"  Pre-trim: start={start_time}s, duration={duration}s")
    try:
        dsp.fracture(
            input_path,
            output_path,
            split_by,
            length_ms,
            percent,
            threshold_db,
            start_time,
            duration,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during fracturing: {e}", err=True)
        sys.exit(1)


@cli.command(name="amplitude")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--gain",
    "gain_db",
    type=str,
    default="0.0",
    help="Volume gain adjustment in dB (float or shape:val envelope)",
)
@click.option(
    "--normalize/--no-normalize",
    "normalize",
    default=False,
    help="Enable peak normalization",
)
@click.option(
    "--loudness",
    is_flag=True,
    help="Apply ISO 226 equal-loudness curve matching the gain change",
)
@click.option(
    "--ref-level",
    type=float,
    default=65.0,
    help="Equal loudness reference level in phons",
)
def amplitude(input_path, output_path, gain_db, normalize, loudness, ref_level):
    """
    Adjusts the volume/amplitude of an audio file, with optional equal-loudness modeling.
    """
    echo("Adjusting amplitude...")
    echo(f"  Input: {input_path}")
    echo(f"  Output: {output_path}")
    if loudness:
        echo(f"  Loudness Curve Modeling: Enabled (Reference Level: {ref_level} phons)")
    try:
        try:
            gain_val = float(gain_db)
        except ValueError:
            gain_val = gain_db
        dsp.amplitude(
            input_path,
            output_path,
            gain_db=gain_val,
            normalize=normalize,
            loudness=loudness,
            reference_level=ref_level,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error during amplitude adjustment: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-lowpass")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--frequency", type=str, default="1000.0", help="Cutoff frequency in Hz")
@click.option("--q", type=str, default="0.707", help="Resonance Q")
def sox_lowpass(input_path, output_path, frequency, q):
    """sox: lowpass filter"""
    try:
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_lowpass(input_path, output_path, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-highpass")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--frequency", type=str, default="1000.0", help="Cutoff frequency in Hz")
@click.option("--q", type=str, default="0.707", help="Resonance Q")
def sox_highpass(input_path, output_path, frequency, q):
    """sox: highpass filter"""
    try:
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_highpass(input_path, output_path, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-equalizer")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--frequency", type=str, default="1000.0", help="Center frequency in Hz")
@click.option("--q", type=str, default="1.0", help="Bandwidth Q")
@click.option("--gain", "gain_db", type=str, default="0.0", help="Band gain in dB")
def sox_equalizer(input_path, output_path, frequency, q, gain_db):
    """sox: equalizer peaking filter"""
    try:
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        try:
            g_val = float(gain_db)
        except ValueError:
            g_val = gain_db
        dsp.sox_equalizer(
            input_path, output_path, frequency=f_val, q=q_val, gain_db=g_val
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-tremolo")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--speed", type=str, default="5.0", help="Modulation speed in Hz")
@click.option(
    "--depth", type=str, default="40.0", help="Modulation depth in percent (0-100)"
)
def sox_tremolo(input_path, output_path, speed, depth):
    """sox: tremolo amplitude modulation"""
    try:
        try:
            s_val = float(speed)
        except ValueError:
            s_val = speed
        try:
            d_val = float(depth)
        except ValueError:
            d_val = depth
        dsp.sox_tremolo(input_path, output_path, speed=s_val, depth=d_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-overdrive")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--gain", "gain_db", type=str, default="20.0", help="Drive gain in dB")
@click.option("--colour", type=str, default="20.0", help="Distortion colour factor")
def sox_overdrive(input_path, output_path, gain_db, colour):
    """sox: overdrive distortion"""
    try:
        try:
            g_val = float(gain_db)
        except ValueError:
            g_val = gain_db
        try:
            c_val = float(colour)
        except ValueError:
            c_val = colour
        dsp.sox_overdrive(input_path, output_path, gain_db=g_val, colour=c_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-echo")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--gain-in", type=float, default=0.6, help="Input volume scaler")
@click.option("--gain-out", type=float, default=0.4, help="Output volume scaler")
@click.option(
    "--delays", type=str, default="200,400", help="Comma-separated delay times in ms"
)
@click.option(
    "--decays", type=str, default="0.5,0.25", help="Comma-separated tap decays"
)
def sox_echo(input_path, output_path, gain_in, gain_out, delays, decays):
    """sox: multi-tap echo"""
    try:
        dsp.sox_echo(
            input_path,
            output_path,
            gain_in=gain_in,
            gain_out=gain_out,
            delays=delays,
            decays=decays,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-reverb")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--room-size", type=float, default=0.5, help="Room size factor (0.0 to 1.0)"
)
@click.option(
    "--wet-gain", type=float, default=0.33, help="Reverb mix gain (0.0 to 1.0)"
)
@click.option(
    "--dry-gain", type=float, default=0.5, help="Dry signal mix gain (0.0 to 1.0)"
)
def sox_reverb(input_path, output_path, room_size, wet_gain, dry_gain):
    """sox: Freeverb room reverb"""
    try:
        dsp.sox_reverb(
            input_path,
            output_path,
            room_size=room_size,
            wet_gain=wet_gain,
            dry_gain=dry_gain,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-flanger")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--delay", "delay_ms", type=float, default=2.0, help="Base delay in ms")
@click.option(
    "--depth", "depth_ms", type=float, default=2.0, help="Modulation sweep depth in ms"
)
@click.option("--speed", type=str, default="0.5", help="Sweep LFO speed in Hz")
@click.option("--feedback", type=float, default=50.0, help="Feedback percent (0 to 95)")
def sox_flanger(input_path, output_path, delay_ms, depth_ms, speed, feedback):
    """sox: modulated flanger delay"""
    try:
        try:
            s_val = float(speed)
        except ValueError:
            s_val = speed
        dsp.sox_flanger(
            input_path,
            output_path,
            delay_ms=delay_ms,
            depth_ms=depth_ms,
            speed=s_val,
            feedback=feedback,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-chorus")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--delay", "delay_ms", type=float, default=15.0, help="Base voice delay in ms"
)
@click.option(
    "--depth", "depth_ms", type=float, default=3.0, help="Modulation sweep depth in ms"
)
@click.option("--speed", type=float, default=0.5, help="Sweep LFO speed in Hz")
def sox_chorus(input_path, output_path, delay_ms, depth_ms, speed):
    """sox: chorus ensemble effect"""
    try:
        dsp.sox_chorus(
            input_path, output_path, delay_ms=delay_ms, depth_ms=depth_ms, speed=speed
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-phaser")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--speed", type=str, default="0.5", help="Sweep LFO speed in Hz")
@click.option(
    "--f-min", type=float, default=100.0, help="Minimum sweep frequency in Hz"
)
@click.option(
    "--f-max", type=float, default=2000.0, help="Maximum sweep frequency in Hz"
)
@click.option("--feedback", type=float, default=50.0, help="Phasing feedback depth")
def sox_phaser(input_path, output_path, speed, f_min, f_max, feedback):
    """sox: phase sweep phaser"""
    try:
        try:
            s_val = float(speed)
        except ValueError:
            s_val = speed
        dsp.sox_phaser(
            input_path,
            output_path,
            speed=s_val,
            f_min=f_min,
            f_max=f_max,
            feedback=feedback,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-allpass")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--frequency", type=str, default="1000.0", help="Cutoff frequency in Hz")
@click.option("--q", type=str, default="0.707", help="Resonance Q")
def sox_allpass(input_path, output_path, frequency, q):
    """sox: allpass filter"""
    try:
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_allpass(input_path, output_path, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-bandpass")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--frequency", type=str, default="1000.0", help="Cutoff frequency in Hz")
@click.option("--q", type=str, default="0.707", help="Resonance Q")
def sox_bandpass(input_path, output_path, frequency, q):
    """sox: bandpass filter"""
    try:
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_bandpass(input_path, output_path, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-bandreject")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--frequency", type=str, default="1000.0", help="Cutoff frequency in Hz")
@click.option("--q", type=str, default="0.707", help="Resonance Q")
def sox_bandreject(input_path, output_path, frequency, q):
    """sox: notch bandreject filter"""
    try:
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_bandreject(input_path, output_path, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-bass")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--gain", "gain_db", type=str, default="0.0", help="Shelf gain in dB")
@click.option(
    "--frequency", type=str, default="100.0", help="Shelf cutoff frequency in Hz"
)
@click.option("--q", type=str, default="0.5", help="Shelf slope Q")
def sox_bass(input_path, output_path, gain_db, frequency, q):
    """sox: low-shelf filter"""
    try:
        try:
            g_val = float(gain_db)
        except ValueError:
            g_val = gain_db
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_bass(input_path, output_path, gain_db=g_val, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-treble")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--gain", "gain_db", type=str, default="0.0", help="Shelf gain in dB")
@click.option(
    "--frequency", type=str, default="3000.0", help="Shelf cutoff frequency in Hz"
)
@click.option("--q", type=str, default="0.5", help="Shelf slope Q")
def sox_treble(input_path, output_path, gain_db, frequency, q):
    """sox: high-shelf filter"""
    try:
        try:
            g_val = float(gain_db)
        except ValueError:
            g_val = gain_db
        try:
            f_val = float(frequency)
        except ValueError:
            f_val = frequency
        try:
            q_val = float(q)
        except ValueError:
            q_val = q
        dsp.sox_treble(input_path, output_path, gain_db=g_val, frequency=f_val, q=q_val)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-biquad")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--b0", type=float, default=1.0, help="b0 numerator coefficient")
@click.option("--b1", type=float, default=0.0, help="b1 numerator coefficient")
@click.option("--b2", type=float, default=0.0, help="b2 numerator coefficient")
@click.option("--a0", type=float, default=1.0, help="a0 denominator coefficient")
@click.option("--a1", type=float, default=0.0, help="a1 denominator coefficient")
@click.option("--a2", type=float, default=0.0, help="a2 denominator coefficient")
def sox_biquad(input_path, output_path, b0, b1, b2, a0, a1, a2):
    """sox: arbitrary biquad filter"""
    try:
        dsp.sox_biquad(
            input_path, output_path, b0=b0, b1=b1, b2=b2, a0=a0, a1=a1, a2=a2
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-deemph")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
def sox_deemph(input_path, output_path):
    """sox: deemph playback EQ filter"""
    try:
        dsp.sox_deemph(input_path, output_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-riaa")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
def sox_riaa(input_path, output_path):
    """sox: RIAA playback EQ filter"""
    try:
        dsp.sox_riaa(input_path, output_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-dcshift")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--shift", type=float, default=0.0, help="DC shift offset in range [-1.0, 1.0]"
)
@click.option(
    "--limiter-gain", type=float, default=None, help="Limiter gain to prevent clipping"
)
def sox_dcshift(input_path, output_path, shift, limiter_gain):
    """sox: DC offset shift"""
    try:
        dsp.sox_dcshift(input_path, output_path, shift=shift, limiter_gain=limiter_gain)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-contrast")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--contrast", type=float, default=75.0, help="Contrast enhancement factor [0, 100]"
)
def sox_contrast(input_path, output_path, contrast):
    """sox: dynamic phase contrast enhancer"""
    try:
        dsp.sox_contrast(input_path, output_path, contrast=contrast)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-hilbert")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
def sox_hilbert(input_path, output_path):
    """sox: Hilbert transform 90-degree phase shift"""
    try:
        dsp.sox_hilbert(input_path, output_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-echoes")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--gain-in", type=float, default=0.6, help="Input level gain")
@click.option("--gain-out", type=float, default=0.4, help="Output level gain")
@click.option(
    "--delays", type=str, default="200,400", help="Comma-separated delay times in ms"
)
@click.option(
    "--decays",
    type=str,
    default="0.5,0.25",
    help="Comma-separated delay feedback decays",
)
def sox_echoes(input_path, output_path, gain_in, gain_out, delays, decays):
    """sox: series cascading echoes"""
    try:
        dsp.sox_echoes(
            input_path,
            output_path,
            gain_in=gain_in,
            gain_out=gain_out,
            delays=delays,
            decays=decays,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-mcompand")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--crossover1",
    type=float,
    default=150.0,
    help="Low-to-mid crossover frequency in Hz",
)
@click.option(
    "--crossover2",
    type=float,
    default=3000.0,
    help="Mid-to-high crossover frequency in Hz",
)
@click.option("--low-ratio", type=float, default=1.0, help="Low band compand ratio")
@click.option(
    "--low-thresh", type=float, default=-40.0, help="Low band compand threshold in dB"
)
@click.option("--mid-ratio", type=float, default=1.0, help="Mid band compand ratio")
@click.option(
    "--mid-thresh", type=float, default=-40.0, help="Mid band compand threshold in dB"
)
@click.option("--high-ratio", type=float, default=1.0, help="High band compand ratio")
@click.option(
    "--high-thresh", type=float, default=-40.0, help="High band compand threshold in dB"
)
def sox_mcompand(
    input_path,
    output_path,
    crossover1,
    crossover2,
    low_ratio,
    low_thresh,
    mid_ratio,
    mid_thresh,
    high_ratio,
    high_thresh,
):
    """sox: 3-band multiband compander"""
    try:
        dsp.sox_mcompand(
            input_path,
            output_path,
            crossover1=crossover1,
            crossover2=crossover2,
            low_ratio=low_ratio,
            low_thresh=low_thresh,
            mid_ratio=mid_ratio,
            mid_thresh=mid_thresh,
            high_ratio=high_ratio,
            high_thresh=high_thresh,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-noiseprof")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("profile_path", type=click.Path())
def sox_noiseprof(input_path, profile_path):
    """sox: noise profiling tool"""
    try:
        dsp.sox_noiseprof(input_path, profile_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-noisered")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("profile_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--amount", type=float, default=0.5, help="Noise reduction amount (0.0 to 1.0)"
)
def sox_noisered(input_path, profile_path, output_path, amount):
    """sox: noise reduction using spectral subtraction"""
    try:
        dsp.sox_noisered(input_path, profile_path, output_path, amount=amount)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-pad")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--start", "start_sec", type=float, default=0.0, help="Prepend silence in seconds"
)
@click.option(
    "--end", "end_sec", type=float, default=0.0, help="Append silence in seconds"
)
def sox_pad(input_path, output_path, start_sec, end_sec):
    """sox: prepend/append silence to audio"""
    try:
        dsp.sox_pad(input_path, output_path, start_sec=start_sec, end_sec=end_sec)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-repeat")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--count", type=int, default=1, help="Number of repetitions")
def sox_repeat(input_path, output_path, count):
    """sox: repeat entire audio file"""
    try:
        dsp.sox_repeat(input_path, output_path, count=count)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-fade")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--fade-in",
    "fade_in_sec",
    type=float,
    default=0.0,
    help="Fade-in duration in seconds",
)
@click.option(
    "--fade-out",
    "fade_out_sec",
    type=float,
    default=0.0,
    help="Fade-out duration in seconds",
)
@click.option(
    "--fade-type",
    type=click.Choice(["linear", "cosine"], case_sensitive=False),
    default="linear",
    help="Fade curve type",
)
def sox_fade(input_path, output_path, fade_in_sec, fade_out_sec, fade_type):
    """sox: fade-in and/or fade-out audio"""
    try:
        dsp.sox_fade(
            input_path,
            output_path,
            fade_in_sec=fade_in_sec,
            fade_out_sec=fade_out_sec,
            fade_type=fade_type,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-silence")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--threshold",
    "threshold_db",
    type=float,
    default=-50.0,
    help="Silence threshold in dB",
)
@click.option(
    "--silence-sec", type=float, default=0.1, help="Frame duration in seconds"
)
def sox_silence(input_path, output_path, threshold_db, silence_sec):
    """sox: trim leading/trailing silence"""
    try:
        dsp.sox_silence(
            input_path, output_path, threshold_db=threshold_db, silence_sec=silence_sec
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-trim")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--start", "start_time", type=float, default=0.0, help="Trim start time in seconds"
)
@click.option("--duration", type=float, default=None, help="Trim duration in seconds")
def sox_trim(input_path, output_path, start_time, duration):
    """sox: crop audio to start time and duration"""
    try:
        dsp.sox_trim(input_path, output_path, start_time=start_time, duration=duration)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-oops")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
def sox_oops(input_path, output_path):
    """sox: Out-of-Phase Stereo effect"""
    try:
        dsp.sox_oops(input_path, output_path)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-speed")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--factor", type=float, default=1.0, help="Resampling speed multiplier factor"
)
def sox_speed(input_path, output_path, factor):
    """sox: varispeed resampling"""
    try:
        dsp.sox_speed(input_path, output_path, factor=factor)
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="sox-sinc")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--cutoff-l",
    type=float,
    default=None,
    help="Lowpass/bandpass lower cutoff frequency in Hz",
)
@click.option(
    "--cutoff-h",
    type=float,
    default=None,
    help="Highpass/bandpass upper cutoff frequency in Hz",
)
@click.option(
    "--taps", "num_taps", type=int, default=127, help="FIR filter taps length"
)
def sox_sinc(input_path, output_path, cutoff_l, cutoff_h, num_taps):
    """sox: windowed-sinc FIR filter"""
    try:
        dsp.sox_sinc(
            input_path,
            output_path,
            cutoff_l=cutoff_l,
            cutoff_h=cutoff_h,
            num_taps=num_taps,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="clouds-reverb")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--room-size",
    type=str,
    default="0.5",
    help="Feedback loop decay rate [0, 1] or envelope",
)
@click.option(
    "--damping",
    type=str,
    default="0.5",
    help="High frequency damping/absorption [0, 1] or envelope",
)
@click.option(
    "--diffusion",
    type=str,
    default="0.625",
    help="Allpass filter coefficients [0, 1] or envelope",
)
@click.option(
    "--lfo-rate", type=float, default=1.0, help="Modulation LFO sweep speed multiplier"
)
@click.option(
    "--wet-dry", type=float, default=0.5, help="Wet/Dry signal balance [0, 1]"
)
def clouds_reverb(
    input_path, output_path, room_size, damping, diffusion, lfo_rate, wet_dry
):
    """clouds: Griesinger/Dattorro feedback delay network plate reverb"""
    try:

        def clean_val(v):
            try:
                return float(v)
            except ValueError:
                return v

        dsp.clouds_reverb(
            input_path,
            output_path,
            room_size=clean_val(room_size),
            damping=clean_val(damping),
            diffusion=clean_val(diffusion),
            lfo_rate=lfo_rate,
            wet_dry=wet_dry,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="clouds-beatcutter")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--loop-len-ms",
    type=float,
    default=1000.0,
    help="Loop segment window length in milliseconds",
)
@click.option(
    "--slice-count", type=int, default=8, help="Number of slices inside loop window"
)
@click.option(
    "--speed",
    type=str,
    default="1.0",
    help="Grain playback speed multiplier or envelope",
)
@click.option("--reverse", is_flag=True, help="Play subdivisions backward")
@click.option(
    "--scratch",
    type=str,
    default="0.0",
    help="Manual scrubbing position sweep or envelope",
)
def clouds_beatcutter(
    input_path, output_path, loop_len_ms, slice_count, speed, reverse, scratch
):
    """clouds: looping delay and beat repeat slicer"""
    try:

        def clean_val(v):
            try:
                return float(v)
            except ValueError:
                return v

        dsp.clouds_beatcutter(
            input_path,
            output_path,
            loop_len_ms=loop_len_ms,
            slice_count=slice_count,
            speed=clean_val(speed),
            reverse=reverse,
            scratch=clean_val(scratch),
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="clouds-diffuser")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--size",
    type=int,
    default=4,
    help="Number of all-pass stages in series cascade [1, 8]",
)
@click.option(
    "--coefficient",
    type=str,
    default="0.5",
    help="All-pass reflection feedback coefficient or envelope",
)
@click.option(
    "--delay-ms",
    type=str,
    default="10.0",
    help="Base delay time in ms for first stage or envelope",
)
def clouds_diffuser(input_path, output_path, size, coefficient, delay_ms):
    """clouds: multi-stage series all-pass transient diffuser"""
    try:

        def clean_val(v):
            try:
                return float(v)
            except ValueError:
                return v

        dsp.clouds_diffuser(
            input_path,
            output_path,
            size=size,
            coefficient=clean_val(coefficient),
            delay_ms=clean_val(delay_ms),
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="clouds-corrugator")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--phase-scramble",
    type=str,
    default="0.5",
    help="Spectral phase scrambling randomization or envelope",
)
@click.option(
    "--bit-crush",
    type=int,
    default=0,
    help="Spectral amplitude quantization depth (0 for bypass)",
)
@click.option(
    "--fft-size", type=int, default=1024, help="FFT analysis window size in samples"
)
def clouds_corrugator(input_path, output_path, phase_scramble, bit_crush, fft_size):
    """clouds: spectral phase corrugator and amplitude bitcrusher"""
    try:

        def clean_val(v):
            try:
                return float(v)
            except ValueError:
                return v

        dsp.clouds_corrugator(
            input_path,
            output_path,
            phase_scramble=clean_val(phase_scramble),
            bit_crush=bit_crush,
            fft_size=fft_size,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="moog-ladder")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--cutoff", type=str, default="1000.0", help="Cutoff frequency in Hz or envelope"
)
@click.option(
    "--resonance",
    type=str,
    default="0.1",
    help="Resonance / feedback 0.0 - 1.0 or envelope",
)
@click.option(
    "--model",
    type=click.Choice(["krajeski", "huovilainen", "stilson", "musicdsp", "improved"]),
    default="krajeski",
    help="Circuit topology model name",
)
@click.option("--drive", type=float, default=1.0, help="Input gain/drive multiplier")
@click.option("--normalize", is_flag=True, help="Peak-normalize output to 0 dB")
def moog_ladder(input_path, output_path, cutoff, resonance, model, drive, normalize):
    """moog-ladder: 4-pole Moog ladder lowpass filter with selectable circuit models"""
    try:

        def clean_val(v):
            try:
                return float(v)
            except ValueError:
                return v

        dsp.moog_ladder(
            input_path,
            output_path,
            cutoff=clean_val(cutoff),
            resonance=clean_val(resonance),
            model=model,
            drive=drive,
            normalize=normalize,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="moorer-reverb")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--room-size", type=float, default=0.8, help="Feedback loop decay rate [0.1, 0.99]"
)
@click.option("--damping", type=float, default=0.3, help="HF damping factor [0.0, 0.8]")
@click.option(
    "--wet-dry", type=float, default=0.5, help="Wet/dry mix balance [0.0, 1.0]"
)
@click.option(
    "--width", type=float, default=1.0, help="Stereo width scaling factor [0.0, 2.0]"
)
@click.option("--normalize", is_flag=True, help="Peak-normalize output to 0 dB")
def moorer_reverb(
    input_path, output_path, room_size, damping, wet_dry, width, normalize
):
    """moorer-reverb: James A. Moorer's classic 1979 resonant room/plate reverb"""
    try:
        dsp.moorer_reverb(
            input_path,
            output_path,
            room_size=room_size,
            damping=damping,
            wet_dry=wet_dry,
            width=width,
            normalize=normalize,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="fdn-reverb")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--t60", type=float, default=1.5, help="Decay time in seconds to reach -60 dB"
)
@click.option(
    "--damping", type=float, default=0.4, help="HF loop damping parameter [0.01, 0.99]"
)
@click.option(
    "--wet-dry", type=float, default=0.5, help="Wet/dry mix balance [0.0, 1.0]"
)
@click.option("--normalize", is_flag=True, help="Peak-normalize output to 0 dB")
def fdn_reverb(input_path, output_path, t60, damping, wet_dry, normalize):
    """fdn-reverb: 12-channel Feedback Delay Network (FDN) algorithmic reverb"""
    try:
        dsp.fdn_reverb(
            input_path,
            output_path,
            t60=t60,
            damping=damping,
            wet_dry=wet_dry,
            normalize=normalize,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="tape-delay")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--time-ms", type=float, default=300.0, help="Base delay time in milliseconds"
)
@click.option(
    "--feedback",
    "feedback_pct",
    type=float,
    default=40.0,
    help="Feedback percentage [0.0, 99.0]",
)
@click.option(
    "--wow-rate",
    type=float,
    default=1.0,
    help="Wow slow speed modulation LFO frequency in Hz",
)
@click.option(
    "--wow-depth",
    type=float,
    default=2.0,
    help="Wow modulation sweep depth in milliseconds",
)
@click.option(
    "--flutter-rate",
    type=float,
    default=15.0,
    help="Flutter rapid speed modulation frequency in Hz",
)
@click.option(
    "--flutter-depth",
    type=float,
    default=0.5,
    help="Flutter modulation sweep depth in milliseconds",
)
@click.option(
    "--damping",
    type=float,
    default=0.3,
    help="HF feedback damping parameter [0.0, 0.9]",
)
@click.option(
    "--wet-dry", type=float, default=0.5, help="Wet/dry mix balance [0.0, 1.0]"
)
@click.option("--normalize", is_flag=True, help="Peak-normalize output to 0 dB")
def tape_delay(
    input_path,
    output_path,
    time_ms,
    feedback_pct,
    wow_rate,
    wow_depth,
    flutter_rate,
    flutter_depth,
    damping,
    wet_dry,
    normalize,
):
    """tape-delay: Vintage analog tape delay with wow and flutter speed modulations"""
    try:
        dsp.tape_delay(
            input_path,
            output_path,
            time_ms=time_ms,
            feedback_pct=feedback_pct,
            wow_rate=wow_rate,
            wow_depth=wow_depth,
            flutter_rate=flutter_rate,
            flutter_depth=flutter_depth,
            damping=damping,
            wet_dry=wet_dry,
            normalize=normalize,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="compressor")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--threshold", type=float, default=-20.0, help="Threshold level in dB [-60.0, 0.0]"
)
@click.option(
    "--ratio", type=float, default=4.0, help="Compression slope ratio [1.0, 20.0]"
)
@click.option(
    "--attack-ms",
    type=float,
    default=20.0,
    help="Attack time in milliseconds [0.1, 100.0]",
)
@click.option(
    "--release-ms",
    type=float,
    default=100.0,
    help="Release time in milliseconds [10.0, 1000.0]",
)
@click.option(
    "--knee-width",
    type=float,
    default=6.0,
    help="Soft-knee compression range in dB [0.0, 20.0]",
)
@click.option(
    "--makeup",
    "makeup_gain",
    type=float,
    default=0.0,
    help="Output makeup gain boost in dB [0.0, 24.0]",
)
@click.option("--normalize", is_flag=True, help="Peak-normalize output to 0 dB")
def compressor(
    input_path,
    output_path,
    threshold,
    ratio,
    attack_ms,
    release_ms,
    knee_width,
    makeup_gain,
    normalize,
):
    """compressor: Dynamic range compressor with variable knee and envelope detection"""
    try:
        dsp.compressor(
            input_path,
            output_path,
            threshold=threshold,
            ratio=ratio,
            attack_ms=attack_ms,
            release_ms=release_ms,
            knee_width=knee_width,
            makeup_gain=makeup_gain,
            normalize=normalize,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="multiband-distortion")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--freq1",
    type=float,
    default=150.0,
    help="Low-to-Mid crossover split frequency in Hz",
)
@click.option(
    "--freq2",
    type=float,
    default=2500.0,
    help="Mid-to-High crossover split frequency in Hz",
)
@click.option(
    "--drive-low",
    type=float,
    default=1.0,
    help="Saturation drive multiplier for Low band",
)
@click.option(
    "--drive-mid",
    type=float,
    default=1.0,
    help="Saturation drive multiplier for Mid band",
)
@click.option(
    "--drive-high",
    type=float,
    default=1.0,
    help="Saturation drive multiplier for High band",
)
@click.option(
    "--wet-dry", type=float, default=0.5, help="Wet/dry mix balance [0.0, 1.0]"
)
@click.option("--normalize", is_flag=True, help="Peak-normalize output to 0 dB")
def multiband_distortion(
    input_path,
    output_path,
    freq1,
    freq2,
    drive_low,
    drive_mid,
    drive_high,
    wet_dry,
    normalize,
):
    """multiband-distortion: Multiband saturator waveshaper split by frequency crossover bands"""
    try:
        dsp.multiband_distortion(
            input_path,
            output_path,
            freq1=freq1,
            freq2=freq2,
            drive_low=drive_low,
            drive_mid=drive_mid,
            drive_high=drive_high,
            wet_dry=wet_dry,
            normalize=normalize,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="granular")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--grain-length-ms", type=float, default=50.0, help="Grain length in ms")
@click.option("--density", type=float, default=20.0, help="Grains per second")
@click.option("--jitter-ms", type=float, default=0.0, help="Jitter in ms")
@click.option(
    "--position-distribution",
    type=click.Choice(["uniform", "gaussian"]),
    default="uniform",
    help="Jitter distribution",
)
@click.option(
    "--pitch-range",
    type=float,
    default=0.0,
    help="Random pitch shift range in semitones",
)
@click.option(
    "--time-stretch", type=float, default=1.0, help="Time stretch factor (1.0 = normal)"
)
@click.option(
    "--reverse-prob",
    type=float,
    default=0.0,
    help="Probability of reversing a grain (0.0 to 1.0)",
)
@click.option(
    "--pan-spread", type=float, default=0.0, help="Stereo pan spread (0.0 to 1.0)"
)
@click.option(
    "--cross-correlation", is_flag=True, help="Enable zero-crossing alignment"
)
@click.option("--normalize", is_flag=True, help="Peak-normalize output")
@click.option(
    "--output-length-s", type=float, default=None, help="Force output length in seconds"
)
def granular_cmd(
    input_path,
    output_path,
    grain_length_ms,
    density,
    jitter_ms,
    position_distribution,
    pitch_range,
    time_stretch,
    reverse_prob,
    pan_spread,
    cross_correlation,
    normalize,
    output_length_s,
):
    """granular: Granular Synthesis Effect"""
    try:
        dsp.granular_synth(
            input_path,
            output_path,
            grain_length_ms=grain_length_ms,
            density=density,
            jitter_ms=jitter_ms,
            position_distribution=position_distribution,
            pitch_range=pitch_range,
            time_stretch=time_stretch,
            reverse_prob=reverse_prob,
            pan_spread=pan_spread,
            cross_correlation=cross_correlation,
            normalize=normalize,
            output_length_s=output_length_s,
        )
        echo("Success!")
    except DSP_RUN_EXCEPTIONS as e:
        echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command(name="feedforward")
@click.argument("input_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option("--delay-ms", type=str, default="10.0", help="Delay time in ms")
@click.option("--wet-dry", type=str, default="0.5", help="Wet/dry mix (0.0 to 1.0)")
@click.option("--normalize", is_flag=True, help="Peak-normalize output")
def feedforward_cmd(input_path, output_path, delay_ms, wet_dry, normalize):
    """feedforward: Feed-Forward Delay (Comb Filter)"""
    _run_dsp(
        "feedforward",
        dsp.feedforward_delay,
        in_path=input_path,
        out_path=output_path,
        delay_ms=delay_ms,
        wet_dry=wet_dry,
        normalize=normalize,
    )


@cli.command(name="crusher")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--normfreq", type=str, default="0.1", help="normfreq")
@click.option("--bits", type=str, default="8.0", help="bits")
def cmd_crusher(in_path, out_path, normfreq, bits):
    """crusher processing"""
    _run_dsp(
        "crusher",
        dsp.crusher,
        in_path=in_path,
        out_path=out_path,
        normfreq=normfreq,
        bits=bits,
    )


@cli.command(name="fractional-calculus-compressor")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--threshold", type=str, default="-20", help="threshold")
@click.option("--ratio", type=str, default="4.0", help="ratio")
@click.option("--alpha", type=str, default="0.5", help="alpha")
@click.option("--attack", type=str, default="0.01", help="attack")
@click.option("--release", type=str, default="0.1", help="release")
@click.option("--glow", type=str, default="1.0", help="glow")
def cmd_fractional_calculus_compressor(
    in_path, out_path, threshold, ratio, alpha, attack, release, glow
):
    """fractional-calculus-compressor processing"""
    _run_dsp(
        "fractional-calculus-compressor",
        dsp.fractional_compressor,
        in_path=in_path,
        out_path=out_path,
        threshold=threshold,
        ratio=ratio,
        alpha=alpha,
        attack=attack,
        release=release,
        glow=glow,
    )


@cli.command(name="frequency-splicer")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--interval-type", type=str, default="octave", help="interval_type")
@click.option("--base-freq", type=str, default="100", help="base_freq")
def cmd_frequency_splicer(in_path, out_path, interval_type, base_freq):
    """frequency-splicer processing"""
    _run_dsp(
        "frequency-splicer",
        dsp.create_morphed_signal,
        in_path=in_path,
        out_path=out_path,
        interval_type=interval_type,
        base_freq=base_freq,
    )


@cli.command(name="glitch")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--sample-rate", type=str, default="44100", help="sample_rate")
@click.option("--n-segments", type=str, default="32", help="n_segments")
@click.option("--intensity", type=str, default="0.5", help="intensity")
@click.option("--loop-length", type=str, default="2.0", help="loop_length")
def cmd_glitch(in_path, out_path, sample_rate, n_segments, intensity, loop_length):
    """glitch processing"""
    _run_dsp(
        "glitch",
        dsp.glitch,
        in_path=in_path,
        out_path=out_path,
        sample_rate=sample_rate,
        n_segments=n_segments,
        intensity=intensity,
        loop_length=loop_length,
    )


@cli.command(name="lofi")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--drive", type=str, default="5.0", help="drive")
@click.option("--quantize-q", type=str, default="0.3", help="quantize_q")
@click.option(
    "--reduced-sample-rate", type=str, default="8000", help="reduced_sample_rate"
)
@click.option("--kbps-rate", type=str, default="64", help="kbps_rate")
@click.option("--mp3-iterations", type=str, default="1", help="mp3_iterations")
def cmd_lofi(
    in_path, out_path, drive, quantize_q, reduced_sample_rate, kbps_rate, mp3_iterations
):
    """lofi processing"""
    _run_dsp(
        "lofi",
        dsp.lofi,
        in_path=in_path,
        out_path=out_path,
        drive=drive,
        quantize_q=quantize_q,
        reduced_sample_rate=reduced_sample_rate,
        kbps_rate=kbps_rate,
        mp3_iterations=mp3_iterations,
    )


@cli.command(name="melt-spectrum")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--slice-size", type=str, default="250", help="slice_size")
def cmd_melt_spectrum(in_path, out_path, slice_size):
    """melt-spectrum processing"""
    _run_dsp(
        "melt-spectrum",
        dsp.melt_spectrum_main,
        in_path=in_path,
        out_path=out_path,
        slice_size=slice_size,
    )


@cli.command(name="mono2stereo")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--hi-depth", default=7.5, type=float, help="High freq stereo depth (dB)")
@click.option("--lo-depth", default=3.0, type=float, help="Low freq stereo depth (dB)")
@click.option(
    "--bandwidth",
    default=92.0,
    type=float,
    help="Bandwidth control for alternating panning",
)
@click.option(
    "--phase-mod/--no-phase-mod", default=True, help="Enable LFO phase motion"
)
@click.option("--phase-mod-freq", default=0.66, type=float, help="LFO frequency in Hz")
@click.option("--gain", default=0.0, type=float, help="Total gain (dB)")
def cmd_mono2stereo(
    in_path, out_path, hi_depth, lo_depth, bandwidth, phase_mod, phase_mod_freq, gain
):
    """Creates a synthetic, wide stereo image from a mono source."""
    _run_dsp(
        "mono2stereo",
        dsp.mono2stereo,
        in_path=in_path,
        out_path=out_path,
        hi_depth_db=hi_depth,
        lo_depth_db=lo_depth,
        bandwidth_hz=bandwidth,
        phase_mod=phase_mod,
        phase_mod_freq=phase_mod_freq,
        gain_db=gain,
    )


@cli.command(name="negative-audio")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--threshold", type=str, default="0.2", help="threshold")
@click.option("--ratio", type=str, default="10.0", help="ratio")
@click.option("--attack-ms", type=str, default="5", help="attack_ms")
@click.option("--release-ms", type=str, default="50", help="release_ms")
def cmd_negative_audio(in_path, out_path, threshold, ratio, attack_ms, release_ms):
    """negative-audio processing"""
    _run_dsp(
        "negative-audio",
        dsp.create_negative_waveform,
        in_path=in_path,
        out_path=out_path,
        threshold=threshold,
        ratio=ratio,
        attack_ms=attack_ms,
        release_ms=release_ms,
    )


@cli.command(name="pitch-drift")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--sample-rate", type=str, default="44100", help="sample_rate")
@click.option("--drift-depth", type=str, default="0.1", help="drift_depth")
@click.option("--drift-rate", type=str, default="0.05", help="drift_rate")
def cmd_pitch_drift(in_path, out_path, sample_rate, drift_depth, drift_rate):
    """pitch-drift processing"""
    _run_dsp(
        "pitch-drift",
        dsp.pitch_drift,
        in_path=in_path,
        out_path=out_path,
        sample_rate=sample_rate,
        drift_depth=drift_depth,
        drift_rate=drift_rate,
    )


@cli.command(name="pitch-flutter")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--sample-rate", type=str, default="44100", help="sample_rate")
@click.option("--base-rate", type=str, default="5.0", help="base_rate")
@click.option("--rate-diff", type=str, default="1.0", help="rate_diff")
@click.option("--depth", type=str, default="0.05", help="depth")
def cmd_pitch_flutter(in_path, out_path, sample_rate, base_rate, rate_diff, depth):
    """pitch-flutter processing"""
    _run_dsp(
        "pitch-flutter",
        dsp.flutter,
        in_path=in_path,
        out_path=out_path,
        sample_rate=sample_rate,
        base_rate=base_rate,
        rate_diff=rate_diff,
        depth=depth,
    )


@cli.command(name="spectral-flow-compressor")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--threshold", type=str, default="-20", help="threshold")
@click.option("--ratio", type=str, default="4.0", help="ratio")
@click.option("--viscosity", type=str, default="0.1", help="viscosity")
@click.option("--window-size", type=str, default="1024", help="window_size")
@click.option("--hop-size", type=str, default="256", help="hop_size")
def cmd_spectral_flow_compressor(
    in_path, out_path, threshold, ratio, viscosity, window_size, hop_size
):
    """spectral-flow-compressor processing"""
    _run_dsp(
        "spectral-flow-compressor",
        dsp.spectral_flow_compressor,
        in_path=in_path,
        out_path=out_path,
        threshold=threshold,
        ratio=ratio,
        viscosity=viscosity,
        window_size=window_size,
        hop_size=hop_size,
    )


@cli.command(name="spectral-quantization")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--num-buckets", type=str, default="20", help="num_buckets")
@click.option("--frame-length", type=str, default="2048", help="frame_length")
@click.option("--hop-length", type=str, default="512", help="hop_length")
def cmd_spectral_quantization(in_path, out_path, num_buckets, frame_length, hop_length):
    """spectral-quantization processing"""
    _run_dsp(
        "spectral-quantization",
        dsp.quantize_spectrum_stft,
        in_path=in_path,
        out_path=out_path,
        num_buckets=num_buckets,
        frame_length=frame_length,
        hop_length=hop_length,
    )


@cli.command(name="stereo-rotation")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--angle", type=str, default="0.0", help="angle")
def cmd_stereo_rotation(in_path, out_path, angle):
    """stereo-rotation processing"""
    _run_dsp(
        "stereo-rotation",
        dsp.stereo_rotation,
        in_path=in_path,
        out_path=out_path,
        angle=angle,
    )


@cli.command(name="tape-saturation")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--sample-rate", type=str, default="44100", help="sample_rate")
@click.option("--drive", type=str, default="2.0", help="drive")
@click.option("--warmth", type=str, default="0.1", help="warmth")
@click.option("--output-level", type=str, default="1.0", help="output_level")
def cmd_tape_saturation(in_path, out_path, sample_rate, drive, warmth, output_level):
    """tape-saturation processing"""
    _run_dsp(
        "tape-saturation",
        dsp.tape_saturation,
        in_path=in_path,
        out_path=out_path,
        sample_rate=sample_rate,
        drive=drive,
        warmth=warmth,
        output_level=output_level,
    )


@cli.command(name="temporal-gravity-warp")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--sample-rate", type=str, default="44100", help="sample_rate")
@click.option("--gravity-factor", type=str, default="2.0", help="gravity_factor")
@click.option("--wet-mix", type=str, default="0.5", help="wet_mix")
def cmd_temporal_gravity_warp(in_path, out_path, sample_rate, gravity_factor, wet_mix):
    """temporal-gravity-warp processing"""
    _run_dsp(
        "temporal-gravity-warp",
        dsp.temporal_gravity_warp,
        in_path=in_path,
        out_path=out_path,
        sample_rate=sample_rate,
        gravity_factor=gravity_factor,
        wet_mix=wet_mix,
    )


@cli.command(name="time-slice")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--window-size", type=str, default="512", help="window_size")
def cmd_time_slice(in_path, out_path, window_size):
    """time-slice processing"""
    _run_dsp(
        "time-slice",
        dsp.time_slice_main,
        in_path=in_path,
        out_path=out_path,
        window_size=window_size,
    )


@cli.command(name="topological-dynamics-compressor")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--threshold", type=str, default="-20", help="threshold")
@click.option("--ratio", type=str, default="4.0", help="ratio")
@click.option("--persistence-scale", type=str, default="0.1", help="persistence_scale")
def cmd_topological_dynamics_compressor(
    in_path, out_path, threshold, ratio, persistence_scale
):
    """topological-dynamics-compressor processing"""
    _run_dsp(
        "topological-dynamics-compressor",
        dsp.topological_compressor,
        in_path=in_path,
        out_path=out_path,
        threshold=threshold,
        ratio=ratio,
        persistence_scale=persistence_scale,
    )


@cli.command(name="variable-quantizer")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--sample-rate", type=str, default="44100", help="sample_rate")
@click.option("--frame-size", type=str, default="2048", help="frame_size")
@click.option("--hop-size", type=str, default="512", help="hop_size")
@click.option("--min-quant-bits", type=str, default="4", help="min_quant_bits")
@click.option("--max-quant-bits", type=str, default="16", help="max_quant_bits")
def cmd_variable_quantizer(
    in_path, out_path, sample_rate, frame_size, hop_size, min_quant_bits, max_quant_bits
):
    """variable-quantizer processing"""
    _run_dsp(
        "variable-quantizer",
        dsp.variable_quantizer,
        in_path=in_path,
        out_path=out_path,
        sample_rate=sample_rate,
        frame_size=frame_size,
        hop_size=hop_size,
        min_quant_bits=min_quant_bits,
        max_quant_bits=max_quant_bits,
    )


if __name__ == "__main__":
    cli()


@cli.command(name="auto-tune")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--scale", default="chromatic", help="Musical scale (e.g. chromatic, major, minor)"
)
@click.option("--depth", default=1.0, help="Correction strength (0-1)")
def cmd_auto_tune(in_path, out_path, scale, depth):
    """Apply an auto-tune effect using librosa.pyin with frame-based pitch correction."""
    _run_dsp(
        "auto-tune",
        dsp.autotune,
        in_path=in_path,
        out_path=out_path,
        scale=scale,
        depth=depth,
    )


@cli.command(name="cepstral")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--action",
    default="formants",
    type=click.Choice(["formants", "pitch"]),
    help="Liftering action: formants (envelope) or pitch (fine-structure)",
)
@click.option("--lifter-cutoff", default=50, type=int, help="Cutoff in quefrency bins")
def cmd_cepstral(in_path, out_path, action, lifter_cutoff):
    """Apply real cepstrum liftering for formants or pitch extraction."""
    _run_dsp(
        "cepstral",
        dsp.cepstral_liftering,
        in_path=in_path,
        out_path=out_path,
        action=action,
        lifter_cutoff=lifter_cutoff,
    )


@cli.command(name="flip-freq")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--mid-freq", default=2000.0, type=float, help="Center frequency in Hz")
@click.option(
    "--shift-freq", default=0.0, type=float, help="Post-flip frequency shift in Hz"
)
@click.option(
    "--no-flip",
    is_flag=True,
    help="Disable spectral flipping (only apply shifting and scaling)",
)
def cmd_flip_freq(in_path, out_path, mid_freq, shift_freq, no_flip):
    """Flip and shift frequencies spectrally."""
    _run_dsp(
        "flip-freq",
        dsp.flip_freq,
        in_path=in_path,
        out_path=out_path,
        mid_freq=mid_freq,
        shift_freq=shift_freq,
        flip=not no_flip,
    )


@cli.command(name="log-freq")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--lo-freq", default=32.0, type=float, help="Lower frequency bound in Hz")
@click.option(
    "--hi-freq", default=18000.0, type=float, help="Upper frequency bound in Hz"
)
@click.option(
    "--rand-phase", is_flag=True, help="Randomize phase for a smeared texture"
)
def cmd_log_freq(in_path, out_path, lo_freq, hi_freq, rand_phase):
    """Map frequencies logarithmically."""
    _run_dsp(
        "log-freq",
        dsp.log_freq,
        in_path=in_path,
        out_path=out_path,
        lo_freq=lo_freq,
        hi_freq=hi_freq,
        rand_phase=rand_phase,
    )


@cli.command(name="smear")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--mode",
    type=click.Choice(["smear", "freeze"]),
    default="smear",
    help="Smear or freeze mode",
)
@click.option(
    "--decay-time",
    default=1.0,
    type=float,
    help="Decay time in seconds (for smear mode)",
)
@click.option(
    "--dry-apply",
    type=click.Choice(["none", "subtract", "threshold"]),
    default="none",
    help="Dry application mode",
)
def cmd_smear(in_path, out_path, mode, decay_time, dry_apply):
    """Apply spectral smearing or freezing."""
    _run_dsp(
        "smear",
        dsp.smear,
        in_path=in_path,
        out_path=out_path,
        mode=mode,
        decay_time=decay_time,
        dry_apply=dry_apply,
    )


@cli.command(name="tarnish")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--lo-freq", default=100.0, type=float, help="Lower frequency bound in Hz"
)
@click.option(
    "--hi-freq", default=3000.0, type=float, help="Upper frequency bound in Hz"
)
@click.option(
    "--mode",
    type=click.Choice(["overtones", "all"]),
    default="overtones",
    help="Isolate overtones or all harmonics",
)
@click.option("--residual", is_flag=True, help="Return the removed parts instead")
@click.option(
    "--no-min-phase", is_flag=True, help="Disable minimum-phase reconstruction"
)
def cmd_tarnish(in_path, out_path, lo_freq, hi_freq, mode, residual, no_min_phase):
    """Isolate or remove harmonics dynamically."""
    _run_dsp(
        "tarnish",
        dsp.tarnish,
        in_path=in_path,
        out_path=out_path,
        lo_freq=lo_freq,
        hi_freq=hi_freq,
        mode=mode,
        residual=residual,
        min_phase=not no_min_phase,
    )


@cli.command(name="mindmachine")
@click.argument("in_path1", type=click.Path(exists=True))
@click.argument("in_path2", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--angle", default=25.0, type=float, help="Shift angle in percent (0-100)"
)
def cmd_mindmachine(in_path1, in_path2, out_path, angle):
    """Morph two audio signals together by interleaving their cepstra."""
    click.echo(f"  Input 1: {in_path1}")
    click.echo(f"  Input 2: {in_path2}")

    _run_dsp(
        "mindmachine",
        dsp.mindmachine,
        in_path1=in_path1,
        in_path2=in_path2,
        out_path=out_path,
        angle=angle,
    )


@cli.command(name="extrapolate")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--lo-freq", default=0.0, type=float, help="Lower bound of source band")
@click.option("--hi-freq", default=440.0, type=float, help="Upper bound of source band")
def cmd_extrapolate(in_path, out_path, lo_freq, hi_freq):
    """Extrapolate high frequencies from lower frequencies using LPC."""
    _run_dsp(
        "extrapolate",
        dsp.extrapolate,
        in_path=in_path,
        out_path=out_path,
        lo_freq=lo_freq,
        hi_freq=hi_freq,
    )


@cli.command(name="shrink")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--mode",
    type=click.Choice(["shrink", "expand"]),
    default="shrink",
    help="Scaling mode",
)
@click.option(
    "--factor",
    type=click.Choice(["2", "4", "8", "16"]),
    default="2",
    help="Scaling factor",
)
def cmd_shrink(in_path, out_path, mode, factor):
    """Scale the frequency spectrum (pitch shift without phase vocoder)."""
    _run_dsp(
        "shrink",
        dsp.shrink,
        in_path=in_path,
        out_path=out_path,
        mode=mode,
        factor=int(factor),
    )


@cli.command(name="percussion")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--causal", default=2.0, type=float, help="Weight for positive quefrencies"
)
@click.option(
    "--anticausal", default=0.0, type=float, help="Weight for negative quefrencies"
)
@click.option("--dc", default=1.0, type=float, help="Weight for DC quefrency")
@click.option("--nyquist", default=1.0, type=float, help="Weight for Nyquist quefrency")
def cmd_percussion(in_path, out_path, causal, anticausal, dc, nyquist):
    """Generalized cepstrum lifter to manipulate phase (minimum-phase transformation)."""
    _run_dsp(
        "percussion",
        dsp.percussion,
        in_path=in_path,
        out_path=out_path,
        causal_weight=causal,
        anticausal_weight=anticausal,
        dc_weight=dc,
        nyquist_weight=nyquist,
    )


@cli.command(name="zoom")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--factor",
    type=click.Choice(["2", "4", "8", "16"]),
    default="4",
    help="Zoom factor",
)
@click.option(
    "--target-freq", default=16000.0, type=float, help="Frequency to center the zoom on"
)
def cmd_zoom(in_path, out_path, factor, target_freq):
    """Spectral cropping and decimation (shifts pitch up and time compresses)."""
    _run_dsp(
        "zoom",
        dsp.zoom,
        in_path=in_path,
        out_path=out_path,
        factor=int(factor),
        target_freq=target_freq,
    )


@cli.command(name="contrast")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--contrast-db",
    default=24.0,
    type=float,
    help="Strength of contrast exaggeration (dB)",
)
@click.option(
    "--max-boost", default=36.0, type=float, help="Maximum allowed gain boost (dB)"
)
def cmd_contrast(in_path, out_path, contrast_db, max_boost):
    """Exaggerates the differences between spectral peaks and valleys."""
    _run_dsp(
        "contrast",
        dsp.contrast,
        in_path=in_path,
        out_path=out_path,
        contrast_db=contrast_db,
        max_boost_db=max_boost,
    )


@cli.command(name="spectral-convolve")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("modulator_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--mode",
    type=click.Choice(["circular", "expand", "multiply"]),
    default="circular",
    help="Convolution mode",
)
def cmd_spectral_convolve(in_path, modulator_path, out_path, mode):
    """Performs convolution along the frequency axis of the STFT."""
    _run_dsp(
        "spectral_convolve",
        dsp.spectral_convolve,
        in_path=in_path,
        out_path=out_path,
        modulator_path=modulator_path,
        mode=mode,
    )


@cli.command(name="spectral-envelope")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--gain", default=0.0, type=float, help="Gain adjustment (dB)")
@click.option("--invert", is_flag=True, help="Invert the extracted envelope")
def cmd_spectral_envelope(in_path, out_path, gain, invert):
    """Extracts the spectral envelope (formants)."""
    _run_dsp(
        "spectral_envelope",
        dsp.spectral_envelope,
        in_path=in_path,
        out_path=out_path,
        gain_db=gain,
        invert=invert,
    )


@cli.command(name="analyze")
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "--json", "as_json", is_flag=True, help="Emit analysis results as JSON."
)
def cmd_analyze(input_path, as_json):
    """Analyze an audio file for levels, dual-mono status, BPM, and musical key."""
    import dataclasses
    import json

    try:
        result = dsp.analyze_audio(input_path)
    except DSP_RUN_EXCEPTIONS as exc:
        echo(f"Error during audio analysis: {exc}", err=True)
        raise SystemExit(1) from exc

    if as_json:
        echo(json.dumps(dataclasses.asdict(result), indent=2))
        return

    echo(f"File:        {input_path}")
    echo(f"Duration:    {result.duration_sec:.3f}s")
    echo(f"Sample Rate: {result.sample_rate} Hz")
    echo(f"Channels:    {result.channels} (dual-mono: {result.is_dual_mono})")
    echo(f"Peak / RMS:  {result.peak_db:.2f} dBFS / {result.rms_db:.2f} dBFS")
    echo(
        f"BPM:         {result.bpm if result.bpm is not None else 'N/A'} "
        f"(confidence: {result.periodicity_confidence:.2f})"
    )
    echo(
        f"Key:         {result.musical_key if result.musical_key is not None else 'N/A'}"
    )


@cli.command(name="extract")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option(
    "--multi-sample",
    is_flag=True,
    help="Extract multiple candidate slices from longer recordings.",
)
@click.option("--min-samples", type=int, default=1, help="Minimum samples to extract.")
@click.option("--max-samples", type=int, default=5, help="Maximum samples to extract.")
@click.option(
    "--min-duration", type=float, default=1.0, help="Minimum sample duration (seconds)."
)
@click.option(
    "--max-duration", type=float, default=8.0, help="Maximum sample duration (seconds)."
)
@click.option(
    "--fade-ms", type=float, default=1.0, help="Loop-edge fade length in milliseconds."
)
@click.option(
    "--loop-fade/--no-loop-fade",
    default=True,
    help="Apply click-free edge fades to extracted samples.",
)
@click.option(
    "--trim-silence/--no-trim-silence",
    default=True,
    help="Trim leading/trailing silence on short passthrough files.",
)
@click.option(
    "--tag/--no-tag",
    default=True,
    help="Embed ID3v2.4 metadata (BPM, key, provenance) in WAV outputs.",
)
@click.option(
    "--smpl/--no-smpl",
    default=True,
    help="Embed RIFF 'smpl' forward loop chunk in WAV outputs.",
)
def cmd_extract(
    in_path,
    out_path,
    multi_sample,
    min_samples,
    max_samples,
    min_duration,
    max_duration,
    fade_ms,
    loop_fade,
    trim_silence,
    tag,
    smpl,
):
    """Extract musical loops, pads, or one-shots using hybrid DSP analysis."""
    _run_dsp(
        "Sample Extraction",
        dsp.extract_samples,
        in_path=in_path,
        out_path=out_path,
        multi_sample=multi_sample,
        min_samples=min_samples,
        max_samples=max_samples,
        min_duration=min_duration,
        max_duration=max_duration,
        fade_ms=fade_ms,
        ensure_loop=loop_fade,
        trim_silence=trim_silence,
        tag_metadata=tag,
        write_smpl=smpl,
    )


@cli.command(name="tag")
@click.argument("in_path", type=click.Path(exists=True))
@click.argument("out_path", type=click.Path())
@click.option("--album", type=str, default=None, help="Album tag (defaults to parent dir).")
@click.option("--source", type=str, default="file", help="Media source label (e.g. file, minidisc, CD).")
@click.option("--bpm", type=float, default=None, help="Explicit BPM tag (overrides auto-detect).")
@click.option("--key", type=str, default=None, help="Explicit musical key tag (e.g. Am, C).")
@click.option("--dsp-chain", type=str, default=None, help="Optional DSP provenance string.")
@click.option(
    "--auto-analyze/--no-auto-analyze",
    default=True,
    help="Auto-detect BPM and key when not provided.",
)
@click.option(
    "--smpl/--no-smpl",
    default=True,
    help="Embed RIFF 'smpl' forward loop chunk in WAV output.",
)
def cmd_tag(in_path, out_path, album, source, bpm, key, dsp_chain, auto_analyze, smpl):
    """Embed ID3v2.4 metadata and optional RIFF 'smpl' loop chunk into a WAV file."""
    _run_dsp(
        "WAV Tagging",
        dsp.tag_wav_file,
        source_path=in_path,
        target_path=out_path,
        auto_analyze=auto_analyze,
        write_smpl=smpl,
        album=album,
        source=source,
        bpm=bpm,
        key=key,
        dsp_chain=dsp_chain,
    )


@cli.command(name="batch")
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "-o",
    "--output-dir",
    type=click.Path(),
    required=True,
    help="Directory to write processed batch outputs.",
)
@click.option("-r", "--recursive", is_flag=True, help="Scan input directory recursively.")
@click.option(
    "--chain",
    type=str,
    default=None,
    help="Predefined DSP chain string (e.g. 'reverse,pvoc:stretch=1.5') or JSON file.",
)
@click.option(
    "--random",
    "random_mode",
    is_flag=True,
    help="Apply a random DSP effect chain to each candidate file.",
)
@click.option("--steps", type=int, default=None, help="Fixed number of random steps per file.")
@click.option("--min-fx", type=int, default=1, help="Minimum random effects per file.")
@click.option("--max-fx", type=int, default=3, help="Maximum random effects per file.")
@click.option("--seed", type=int, default=None, help="Random seed for reproducible batch runs.")
@click.option(
    "--extract",
    "extract_first",
    is_flag=True,
    help="Extract candidate samples from each input before applying effects.",
)
@click.option("--multi-sample", is_flag=True, help="Extract multiple samples per input file.")
@click.option("--min-samples", type=int, default=1, help="Minimum extracted samples per file.")
@click.option("--max-samples", type=int, default=5, help="Maximum extracted samples per file.")
@click.option("--min-duration", type=float, default=1.0, help="Min extracted duration (s).")
@click.option("--max-duration", type=float, default=8.0, help="Max extracted duration (s).")
@click.option(
    "--naming",
    type=click.Choice(["descriptive", "sequential", "source"]),
    default="descriptive",
    help="Output filename strategy.",
)
@click.option(
    "--group-by",
    type=click.Choice(["none", "type", "album"]),
    default="none",
    help="Optional output subdirectory grouping.",
)
@click.option("--workers", type=int, default=0, help="Parallel worker count (0 = auto).")
@click.option(
    "--max-total-samples",
    type=int,
    default=0,
    help="Global cap on output samples across the run (0 = unlimited).",
)
@click.option("--overwrite", is_flag=True, help="Overwrite existing output files.")
@click.option("--dry-run", is_flag=True, help="Preview planned outputs without processing.")
@click.option(
    "--tag/--no-tag",
    default=True,
    help="Embed ID3v2.4 metadata and DSP chain provenance into WAV outputs.",
)
@click.option(
    "--smpl/--no-smpl",
    default=True,
    help="Embed RIFF 'smpl' loop chunk into WAV outputs.",
)
def cmd_batch(
    input_path,
    output_dir,
    recursive,
    chain,
    random_mode,
    steps,
    min_fx,
    max_fx,
    seed,
    extract_first,
    multi_sample,
    min_samples,
    max_samples,
    min_duration,
    max_duration,
    naming,
    group_by,
    workers,
    max_total_samples,
    overwrite,
    dry_run,
    tag,
    smpl,
):
    """Batch-process audio files with a predefined DSP chain or random effects."""
    from .batch import BatchConfig, parse_chain_spec, run_batch
    from .dsp_modules.extract import ExtractConfig

    if chain and random_mode:
        raise click.UsageError("Use either --chain or --random, not both.")

    try:
        parsed_chain = parse_chain_spec(chain) if chain else ()
        batch_cfg = BatchConfig(
            output_dir=Path(output_dir),
            recursive=recursive,
            naming_strategy=naming,
            group_by=group_by,
            overwrite=overwrite,
            dry_run=dry_run,
            workers=workers,
            max_total_samples=max_total_samples,
            extract_first=extract_first,
            extract_config=ExtractConfig(
                multi_sample=multi_sample,
                min_samples=min_samples,
                max_samples=max_samples,
                min_duration=min_duration,
                max_duration=max_duration,
            ),
            tag_outputs=tag,
            write_smpl=smpl,
            chain=parsed_chain,
            random_mode=random_mode,
            steps=steps,
            min_fx=min_fx,
            max_fx=max_fx,
            seed=seed,
        )
        results = run_batch(input_path, batch_cfg)
    except DSP_RUN_EXCEPTIONS as exc:
        echo(f"Error during batch processing: {exc}", err=True)
        raise SystemExit(1) from exc

    processed_count = sum(len(r.output_paths) for r in results if r.status == "processed")
    failed_count = sum(1 for r in results if r.status == "failed")
    echo(
        f"Batch complete: {len(results)} input(s), {processed_count} output(s), {failed_count} failed."
    )
    if failed_count > 0:
        raise SystemExit(1)
