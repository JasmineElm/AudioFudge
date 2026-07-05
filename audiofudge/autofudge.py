import os
import random
import shutil
import sys
import tempfile
from math import gcd

import click
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from audiofudge import dsp_modules as dsp
from audiofudge.tui import ALGORITHMS, CATEGORIES

from .logger import echo


def _ensure_finite_audio(path):
    """
    Rewrites audio in-place if it contains NaN/Inf samples.
    Returns True when a rewrite occurred.
    """
    data, sr = dsp.read_audio(path)
    if np.isfinite(data).all():
        return False
    cleaned = np.nan_to_num(data, nan=0.0, posinf=1.0, neginf=-1.0)
    cleaned = np.clip(cleaned, -1.0, 1.0).astype(np.float32, copy=False)
    dsp.write_audio(path, cleaned, sr)
    return True


def get_eligible_algorithms(allowed_categories=None):
    """
    Returns a dictionary of algorithms from ALGORITHMS that:
    1. Are not excluded by user rules (image2sound2image, mono2stereo, stereo2mono, fracture)
    2. Do not require a second input file (like convolve, mutate, ringmod, combines, multiply, stitch)
    3. Do not split outputs into multiple files (like combsplit, split_real_imag)
    """
    eligible = {}
    excluded_keys = {
        "autofudge",
        "image2sound2image",
        "mono2stereo",
        "stereo2mono",
        "fracture",
        "mammut_combsplit",
        "mammut_split_real_imag",
        "sox_noiseprof",
        "sox_noisered",
    }

    # Map algorithms to their categories
    algo_to_category = {}
    for cat_name, cat_algos in CATEGORIES:
        for algo in cat_algos:
            algo_to_category[algo] = cat_name

    for key, info in ALGORITHMS.items():
        if key in excluded_keys:
            continue

        if allowed_categories is not None:
            cat = algo_to_category.get(key)
            if cat and cat not in allowed_categories:
                continue

        # Skip algorithms requiring secondary files
        has_required_file = False
        for p in info.get("params", []):
            if p["type"] == "file":
                if p["name"] in (
                    "filter_file",
                    "target_file",
                    "modulator_file",
                    "multiply_file",
                    "file_b",
                ):
                    has_required_file = True
                    break
        if not has_required_file:
            eligible[key] = info
    return eligible


def randomize_params(algo_key, params_meta):
    """
    Generates a randomized dictionary of parameter values matching the type schema.
    """
    args = {}
    for p in params_meta:
        p_name = p["name"]
        p_type = p["type"]
        param_key = p.get("param_map", p_name)

        if p_type == "file":
            args[param_key] = ""
            continue

        if p_type == "bool":
            args[param_key] = random.choice([True, False])

        elif p_type == "choice":
            val = random.choice(p["choices"])
            if p_name == "target_bit_depth" and val == "highest":
                val = None
            elif (
                p_name
                in ("fft_size", "overlap", "lifter_coeff", "heads", "target_bit_depth")
                and val is not None
            ):
                val = int(val)
            args[param_key] = val

        elif p_type == "int":
            if p_name in ("seed", "size_seed"):
                args[param_key] = random.choice([None, random.randint(1, 1000)])
            elif p_name == "swap_blocks":
                args[param_key] = random.randint(0, 10)
            elif p_name == "blockswap_swaps":
                args[param_key] = random.randint(0, 100)
            elif p_name == "dobler":
                args[param_key] = random.randint(0, 1)
            else:
                default_val = p.get("default", 1)
                if default_val >= 0:
                    args[param_key] = random.randint(
                        max(1, int(default_val / 2)), int(default_val * 2) + 2
                    )
                else:
                    args[param_key] = random.randint(
                        int(default_val * 2) - 2, min(-1, int(default_val / 2))
                    )

        elif p_type == "float":
            # Custom ranges for musical and safe results
            if p_name in ("stretch", "stretch_ratio"):
                args[param_key] = random.uniform(0.3, 3.0)
            elif p_name == "stretch_exponent":
                args[param_key] = random.uniform(0.7, 1.5)
            elif p_name in ("shift", "pitch_shift"):
                args[param_key] = random.uniform(-12.0, 12.0)
            elif p_name == "feedback":
                args[param_key] = random.uniform(0.0, 85.0)
            elif p_name in ("gate_thresh", "gate_thresh_db", "threshold_db"):
                args[param_key] = random.uniform(-80.0, -15.0)
            elif p_name == "threshold_level":
                args[param_key] = random.uniform(0.0, 0.1)
            elif p_name == "wobble_freq":
                args[param_key] = random.uniform(0.0, 10.0)
            elif p_name == "wobble_amp":
                args[param_key] = random.uniform(0.0, 0.3)
            elif p_name == "density":
                args[param_key] = random.uniform(5.0, 40.0)
            elif p_name in ("grain_dur", "grain_size"):
                args[param_key] = random.uniform(0.05, 0.3)
            elif p_name in (
                "grain_size_var",
                "grain_start_var",
                "time_var",
                "pitch_var",
                "pan_var",
            ):
                args[param_key] = random.uniform(0.0, 0.5)
            elif p_name == "filter_freq":
                args[param_key] = random.uniform(300.0, 4000.0)
            elif p_name == "resonance":
                args[param_key] = random.uniform(0.0, 80.0)
            elif p_name == "width":
                args[param_key] = random.uniform(0.0, 2.0)
            elif p_name == "phase_random":
                args[param_key] = random.uniform(0.0, 0.4)
            elif p_name == "phase_scale":
                args[param_key] = random.uniform(0.5, 1.5)
            elif p_name == "phase_shift":
                args[param_key] = random.uniform(0.0, 3.14159)
            elif p_name == "mirror_freq":
                args[param_key] = random.choice([0.0, random.uniform(5000.0, 15000.0)])
            elif p_name == "blockswap_size":
                args[param_key] = random.uniform(0.0, 20.0)
            elif p_name == "gain_multiplier":
                args[param_key] = random.uniform(0.8, 1.2)
            else:
                default_val = p.get("default", 0.0)
                if default_val is None:
                    args[param_key] = None
                elif default_val == 0.0:
                    args[param_key] = random.uniform(-1.0, 1.0)
                else:
                    args[param_key] = random.uniform(
                        0.5 * default_val, 1.5 * default_val
                    )

        elif p_type == "str":
            if p_name == "harmonics":
                harmonic_vals = [0.0] + [
                    float(random.randint(-60, -6)) for _ in range(random.randint(1, 5))
                ]
                args[param_key] = harmonic_vals
            elif p_name == "high_band":
                args[param_key] = random.choice([None, random.randint(10, 500)])
            elif p_name == "target_sr":
                args[param_key] = random.choice([None, 44100, 48000, 22050])
            else:
                args[param_key] = p.get("default", "")

        elif p_type == "envelope":
            # Randomized parameter window shape and value tuple
            shape = random.choice(
                [
                    "sine",
                    "parabolic",
                    "linear_rise",
                    "linear_fall",
                    "random",
                    "flat",
                    "exponential_decay",
                    "exponential_rise",
                    "sigmoid",
                    "logarithmic",
                    "triangle",
                    "bounce",
                ]
            )
            if p_name == "width":
                val = random.uniform(0.0, 2.0)
            elif p_name == "shift":
                val = random.uniform(-12.0, 12.0)
            elif p_name == "omega":
                val = random.uniform(0.0, 1.0)
            elif p_name == "morph":
                val = random.uniform(0.0, 1.0)
            elif p_name == "gain":
                val = random.uniform(-18.0, 6.0)
            elif p_name == "cutoff":
                val = random.uniform(200.0, 4000.0)
            elif p_name == "resonance":
                val = random.uniform(0.0, 0.95)
            else:
                val = float(p.get("default", 0.5))
            args[param_key] = (shape, val)

    return args


def stitch_files(file_paths, output_path):
    """
    Stitches multiple audio files sequentially by concatenating them as float32 numpy arrays.
    Resolves channel count and sample rate mismatches.
    """
    if not file_paths:
        raise ValueError("No files to stitch.")

    # Read metadata to find maximum sample rate and channel count
    max_sr = 0
    max_ch = 0
    for path in file_paths:
        info = sf.info(path)
        if info.samplerate > max_sr:
            max_sr = info.samplerate
        if info.channels > max_ch:
            max_ch = info.channels

    import os

    ext = os.path.splitext(output_path)[1].lower()
    if ext == ".flac" and max_sr > 65535:
        max_sr = 65535

    arrays = []
    for path in file_paths:
        data, sr = dsp.read_audio(path)
        # Resample if sample rate doesn't match
        if sr != max_sr:
            ratio_gcd = gcd(sr, max_sr)
            up = max_sr // ratio_gcd
            down = sr // ratio_gcd
            data = resample_poly(data, up, down, axis=0)

        # Convert mono to stereo if channel counts don't match
        ch = data.shape[1]
        if ch != max_ch:
            if max_ch == 2 and ch == 1:
                data = np.hstack([data, data])
            elif max_ch == 1 and ch == 2:
                data = np.mean(data, axis=1, keepdims=True)

        arrays.append(data)

    final_data = np.vstack(arrays)
    dsp.write_audio(output_path, final_data, max_sr)


def main(
    input_path,
    output_path,
    steps,
    min_fx,
    max_fx,
    seed,
    enable_fracture,
    stitch_mode,
    split_by,
    length_ms,
    percent,
    threshold_db,
    start_time,
    duration,
    allowed_categories=None,
):
    """
    Autofudge sequential random DSP processor.
    Selects algorithms randomly, randomizes parameters (including envelopes),
    and chains them sequentially.
    """

    if steps is not None:
        min_fx = steps
        max_fx = steps

    if min_fx > max_fx:
        raise click.BadParameter("min-fx cannot be greater than max-fx")

    if seed is not None:
        random.seed(seed)

    echo("--- AutoFudge Random DSP Pipeline ---")
    echo(f"Input:  {input_path}")
    echo(f"Output: {output_path}")
    if seed is not None:
        echo(f"Seed:   {seed}")
    if enable_fracture:
        echo(f"Mode:   Fracturing Enabled (Stitch: {stitch_mode})")
    else:
        echo("Mode:   Standard Sequential Pipeline")

    eligible = get_eligible_algorithms(allowed_categories)
    eligible_keys = list(eligible.keys())

    # Track overall garbage cleanup
    temp_dirs_to_clean = []

    try:
        if enable_fracture:
            # 1. Create temp directory to hold fractured chunks
            temp_dir = tempfile.mkdtemp()
            temp_dirs_to_clean.append(temp_dir)

            # Get input file duration to scale fracture sizes safely
            input_file_duration = sf.info(input_path).duration
            max_chunks = 30
            min_chunk_ms = max(300.0, (input_file_duration * 1000.0) / max_chunks)

            # Determine split_by
            actual_split_by = split_by
            if actual_split_by == "random":
                actual_split_by = random.choice(["length", "threshold", "vad"])

            # Determine percent
            actual_percent = percent
            if actual_percent == "random":
                actual_percent = random.choice([True, False])
            elif actual_percent == "true":
                actual_percent = True
            else:
                actual_percent = False

            # Determine threshold_db
            if threshold_db == "random":
                actual_threshold_db = random.uniform(-45.0, -30.0)
            else:
                actual_threshold_db = float(threshold_db)

            # Determine length_ms / envelope
            if actual_split_by == "length":
                if length_ms == "random":
                    length_val = random.uniform(
                        min_chunk_ms, max(min_chunk_ms * 2.0, 1500.0)
                    )
                    shape = random.choice(
                        ["sine", "parabolic", "linear_rise", "linear_fall", "flat"]
                    )
                    length_param = (shape, length_val)
                    echo(f"Fracturing file by length: {shape}:{length_val:.1f}ms")
                else:
                    if isinstance(length_ms, str) and ":" in length_ms:
                        parts = length_ms.split(":")
                        shape = parts[0]
                        val = float(parts[1])
                        length_param = (shape, val)
                    else:
                        try:
                            val = float(length_ms)
                            length_param = val
                        except ValueError:
                            length_param = length_ms
                    echo(
                        f"Fracturing file by length: {length_param} (percent: {actual_percent})"
                    )
            else:
                length_param = 1000.0
                if actual_split_by == "threshold":
                    echo(
                        f"Fracturing file by silence threshold: {actual_threshold_db:.1f}dB"
                    )
                else:
                    echo(
                        f"Fracturing file by VAD threshold: {actual_threshold_db:.1f}dB"
                    )

            # Perform fracture
            dsp.fracture(
                input_path,
                os.path.join(temp_dir, "chunk.wav"),
                split_by=actual_split_by,
                length_ms=length_param,
                percent=actual_percent,
                threshold_db=actual_threshold_db,
                start_time=start_time,
                duration=duration,
            )

            # List chunk files
            chunks = sorted(
                [
                    os.path.join(temp_dir, f)
                    for f in os.listdir(temp_dir)
                    if f.startswith("chunk") and f.endswith(".wav")
                ]
            )

            if not chunks:
                raise RuntimeError("No audio chunks were generated by fracture.")

            echo(f"Generated {len(chunks)} audio chunks.")

            processed_chunks = []

            # 2. Process each chunk separately with randomized number of functions
            for i, chunk in enumerate(chunks):
                num_steps = random.randint(min_fx, max_fx)

                if num_steps == 0:
                    echo(
                        f"\n[Chunk {i + 1}/{len(chunks)}] Keeping original chunk (0 functions)"
                    )
                    processed_chunks.append(chunk)
                    continue

                echo(
                    f"\n[Chunk {i + 1}/{len(chunks)}] Applying {num_steps} random functions:"
                )

                current_input = chunk
                chunk_temp_files = []

                for step in range(num_steps):
                    algo_key = random.choice(eligible_keys)
                    algo_info = eligible[algo_key]
                    title = algo_info["title"]
                    func = algo_info["func"]
                    if isinstance(func, str):
                        func = getattr(dsp, func)

                    fd, path_str = tempfile.mkstemp(suffix=".wav", dir=temp_dir)
                    os.close(fd)
                    step_output = path_str
                    chunk_temp_files.append(step_output)

                    params = randomize_params(algo_key, algo_info.get("params", []))

                    # Format log
                    formatted_params = {}
                    for k, v in params.items():
                        if isinstance(v, tuple):
                            formatted_params[k] = f"{v[0]}:{v[1]:.3f}"
                        elif isinstance(v, float):
                            formatted_params[k] = f"{v:.3f}"
                        else:
                            formatted_params[k] = str(v)
                    echo(f"  (Step {step + 1}/{num_steps}) {title}: {formatted_params}")

                    func_args = {"in_path": current_input, "out_path": step_output}
                    func_args.update(params)
                    if _ensure_finite_audio(current_input):
                        echo(
                            "    Sanitized non-finite samples in input chunk before processing."
                        )
                    try:
                        func(**func_args)
                        if _ensure_finite_audio(step_output):
                            echo(
                                "    Sanitized non-finite samples in output chunk after processing."
                            )

                        current_input = step_output
                    except Exception as e:
                        echo(f"    [Skipped] {algo_key} failed: {e}", err=True)

                processed_chunks.append(current_input)

            # 3. Stitch back together
            if stitch_mode == "arbitrary":
                echo(
                    "\nStitching chunks back together in arbitrary (shuffled) order..."
                )
                random.shuffle(processed_chunks)
            elif stitch_mode == "reverse":
                echo("\nStitching chunks back together in reverse order...")
                processed_chunks.reverse()
            elif stitch_mode == "outside-in":
                echo("\nStitching chunks back together outside-in...")
                n = len(processed_chunks)
                new_chunks = []
                for i in range((n + 1) // 2):
                    new_chunks.append(processed_chunks[i])
                    if i != n - 1 - i:
                        new_chunks.append(processed_chunks[n - 1 - i])
                processed_chunks = new_chunks
            elif stitch_mode == "inside-out":
                echo("\nStitching chunks back together inside-out...")
                n = len(processed_chunks)
                new_chunks = []
                for i in range((n + 1) // 2):
                    new_chunks.append(processed_chunks[i])
                    if i != n - 1 - i:
                        new_chunks.append(processed_chunks[n - 1 - i])
                processed_chunks = new_chunks[::-1]
            else:
                echo("\nStitching chunks back together in original sequence...")

            stitch_files(processed_chunks, output_path)
            echo(f"\nSuccess! Final processed file written to {output_path}")

        else:
            # Standard sequential pipeline on the whole file
            if steps is None:
                steps = random.randint(min_fx, max_fx)
            echo(f"Steps:  {steps}")

            current_input = input_path
            temp_files = []

            for idx in range(steps):
                algo_key = random.choice(eligible_keys)
                algo_info = eligible[algo_key]
                title = algo_info["title"]
                func = algo_info["func"]
                if isinstance(func, str):
                    func = getattr(dsp, func)

                if idx == steps - 1:
                    step_output = output_path
                else:
                    fd, path_str = tempfile.mkstemp(suffix=".wav")
                    os.close(fd)
                    step_output = path_str
                    temp_files.append(step_output)

                params = randomize_params(algo_key, algo_info.get("params", []))

                echo(f"\n[Step {idx + 1}/{steps}] Applying: {title} ({algo_key})")
                formatted_params = {}
                for k, v in params.items():
                    if isinstance(v, tuple):
                        formatted_params[k] = f"{v[0]}:{v[1]:.3f}"
                    elif isinstance(v, float):
                        formatted_params[k] = f"{v:.3f}"
                    else:
                        formatted_params[k] = str(v)
                echo(f"  Parameters: {formatted_params}")

                func_args = {"in_path": current_input, "out_path": step_output}
                func_args.update(params)
                if _ensure_finite_audio(current_input):
                    echo("  Sanitized non-finite samples in input before processing.")
                try:
                    func(**func_args)
                    if _ensure_finite_audio(step_output):
                        echo(
                            "  Sanitized non-finite samples in output after processing."
                        )

                    current_input = step_output
                except Exception as e:
                    echo(f"  [Skipped] {algo_key} failed: {e}", err=True)

            echo(f"\nSuccess! Final processed file written to {output_path}")

    except Exception as e:
        import traceback

        traceback.print_exc()
        echo(f"\nError during AutoFudge processing: {e}", err=True)
        sys.exit(1)

    finally:
        # Clean up temporary directories and files
        for d in temp_dirs_to_clean:
            if os.path.exists(d):
                try:
                    shutil.rmtree(d)
                except Exception:
                    pass
