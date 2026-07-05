"""DSP module for Envelopes."""

import numpy as np
import soundfile as sf
from scipy.signal import resample as _sp_resample
from typing import Union, Tuple


def parse_envelope(
    param_val: Union[float, Tuple[str, float], str, None],
    num_steps: int,
    default_val: float = 0.5,
) -> np.ndarray:
    """
    Parses a parameter value into a 1D numpy array envelope of length num_steps.
    """
    shape: str
    val: Union[float, str]

    if param_val is None:
        shape, val = "flat", default_val
    elif isinstance(param_val, (int, float)):
        shape, val = "flat", float(param_val)
    elif isinstance(param_val, tuple):
        shape, val = param_val
    elif isinstance(param_val, str):
        try:
            val = float(param_val)
            shape = "flat"
        except ValueError:
            if ":" in param_val:
                parts = param_val.split(":", 1)
                shape = parts[0].strip().lower()
                if shape.startswith("audio_file"):
                    val = parts[1].strip()
                else:
                    try:
                        val = float(parts[1])
                    except ValueError:
                        val = default_val
            else:
                shape = param_val.strip().lower()
                val = default_val
    else:
        shape, val = "flat", default_val

    is_inverted = False
    if isinstance(shape, str) and (
        shape.endswith("_inv") or shape.endswith("_inverted")
    ):
        is_inverted = True
        if shape.endswith("_inv"):
            shape = shape[:-4]
        else:
            shape = shape[:-9]

    x = np.linspace(0, 1, num_steps)
    if shape == "parabolic":
        curve = 1.0 - (2.0 * x - 1.0) ** 2
    elif shape == "sine":
        curve = 0.5 + 0.5 * np.sin(2 * np.pi * x)
    elif shape == "random":
        rng = np.random.default_rng(42)
        curve = rng.uniform(0.0, 1.0, num_steps)
    elif shape == "linear_rise":
        curve = x
    elif shape == "linear_fall":
        curve = 1.0 - x
    elif shape in ("exponential_decay", "exponential", "decay"):
        curve = np.exp(-5.0 * x)
    elif shape in ("exponential_rise", "rise"):
        curve = 1.0 - np.exp(-5.0 * x)
    elif shape in ("sigmoid", "smoothstep", "s_curve"):
        curve = 3.0 * (x**2) - 2.0 * (x**3)
    elif shape == "logarithmic":
        curve = np.log10(1.0 + 9.0 * x)
    elif shape == "triangle":
        curve = 1.0 - 2.0 * np.abs(x - 0.5)
    elif shape == "bounce":
        curve = np.exp(-3.0 * x) * np.cos(4.0 * np.pi * x)
    elif shape == "audio_file":
        # val holds the path to an audio file (and optional :scale suffix).
        # The file is loaded, mixed to mono, abs-valued, resampled to
        # num_steps, and peak-normalised to [0..1].
        path_str = str(val) if not isinstance(val, str) else val
        # Support optional "path:scale" syntax from the string parser.
        scale = 1.0
        if path_str.count(":") >= 1:
            # Avoid splitting Windows drive letters (single char before ":")
            last_sep = path_str.rfind(":")
            maybe_scale = path_str[last_sep + 1 :]
            # Only treat it as a scale if the part after the last colon is numeric
            # and the path part still looks like a filesystem path.
            try:
                scale = float(maybe_scale)
                path_str = path_str[:last_sep]
            except ValueError:
                pass  # last colon is part of the path, no scale suffix

        try:
            audio_data, _ = sf.read(path_str, always_2d=True)
        except Exception as exc:
            raise RuntimeError(
                f"audio_file envelope: cannot load '{path_str}': {exc}"
            ) from exc

        # Mix to mono and extract amplitude envelope.
        mono = audio_data.mean(axis=1)
        amp = np.abs(mono).astype(np.float64)

        # Resample to num_steps (sinc-quality via scipy).
        if len(amp) != num_steps:
            amp = _sp_resample(amp, num_steps)

        # Clip negatives that can appear after sinc resampling.
        amp = np.clip(amp, 0.0, None)

        # Peak-normalise to [0..1], then apply the requested scale.
        peak = amp.max()
        if peak > 1e-9:
            amp /= peak
        curve = amp * scale
        # Return early — inversion is handled below by the shared logic.
        if is_inverted:
            curve = 1.0 - curve
        return curve
    else:  # "flat"
        curve = np.ones(num_steps)

    if is_inverted:
        curve = 1.0 - curve

    return curve * float(val)
