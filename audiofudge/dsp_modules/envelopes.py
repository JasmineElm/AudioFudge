"""DSP module for Envelopes."""

from __future__ import annotations

from contextlib import suppress
from typing import Callable

import numpy as np
import soundfile as sf
from scipy.signal import resample as _sp_resample


def _parse_string_spec(param_val: str, default_val: float) -> tuple[str, float | str]:
    """Parse a string envelope specification into (shape, value)."""
    try:
        return "flat", float(param_val)
    except ValueError:
        pass
    if ":" not in param_val:
        return param_val.strip().lower(), default_val
    shape_part, val_part = param_val.split(":", 1)
    shape = shape_part.strip().lower()
    if shape.startswith("audio_file"):
        return shape, val_part.strip()
    try:
        return shape, float(val_part)
    except ValueError:
        return shape, default_val


def _parse_envelope_spec(
    param_val: float | tuple[str, float] | str | None,
    default_val: float,
) -> tuple[str, float | str, bool]:
    """Normalize an envelope input into (shape, value, is_inverted)."""
    shape: str
    val: float | str
    if param_val is None:
        shape, val = "flat", default_val
    elif isinstance(param_val, (int, float)):
        shape, val = "flat", float(param_val)
    elif isinstance(param_val, tuple):
        shape, val = param_val
    elif isinstance(param_val, str):
        shape, val = _parse_string_spec(param_val, default_val)
    else:
        shape, val = "flat", default_val

    is_inverted = False
    if isinstance(shape, str) and shape.endswith(("_inv", "_inverted")):
        is_inverted = True
        shape = shape[:-4] if shape.endswith("_inv") else shape[:-9]
    return shape, val, is_inverted


def _build_audio_file_envelope(
    val: float | str, num_steps: int, is_inverted: bool
) -> np.ndarray:
    """Build an amplitude envelope from an external audio file."""
    path_str = val if isinstance(val, str) else str(val)
    scale = 1.0
    if ":" in path_str:
        last_sep = path_str.rfind(":")
        with suppress(ValueError):
            scale = float(path_str[last_sep + 1 :])
            path_str = path_str[:last_sep]

    try:
        audio_data, _ = sf.read(path_str, always_2d=True)
    except (OSError, RuntimeError, ValueError) as exc:
        raise RuntimeError(
            f"audio_file envelope: cannot load '{path_str}': {exc}"
        ) from exc

    amp = np.abs(audio_data.mean(axis=1)).astype(np.float64)
    if len(amp) != num_steps:
        amp = _sp_resample(amp, num_steps)
    amp = np.clip(amp, 0.0, None)
    peak = amp.max()
    if peak > 1e-9:
        amp /= peak
    curve = amp * scale
    return 1.0 - curve if is_inverted else curve


def _random_curve(_x: np.ndarray, num_steps: int) -> np.ndarray:
    """Generate a deterministic uniform random envelope in [0, 1]."""
    return np.random.default_rng(42).uniform(0.0, 1.0, num_steps)


_SHAPE_GENERATORS: dict[str, Callable[[np.ndarray, int], np.ndarray]] = {
    "parabolic": lambda x, _n: 1.0 - (2.0 * x - 1.0) ** 2,
    "sine": lambda x, _n: 0.5 + 0.5 * np.sin(2 * np.pi * x),
    "random": _random_curve,
    "linear_rise": lambda x, _n: x,
    "linear_fall": lambda x, _n: 1.0 - x,
    "exponential_decay": lambda x, _n: np.exp(-5.0 * x),
    "exponential": lambda x, _n: np.exp(-5.0 * x),
    "decay": lambda x, _n: np.exp(-5.0 * x),
    "exponential_rise": lambda x, _n: 1.0 - np.exp(-5.0 * x),
    "rise": lambda x, _n: 1.0 - np.exp(-5.0 * x),
    "sigmoid": lambda x, _n: 3.0 * (x**2) - 2.0 * (x**3),
    "smoothstep": lambda x, _n: 3.0 * (x**2) - 2.0 * (x**3),
    "s_curve": lambda x, _n: 3.0 * (x**2) - 2.0 * (x**3),
    "logarithmic": lambda x, _n: np.log10(1.0 + 9.0 * x),
    "triangle": lambda x, _n: 1.0 - 2.0 * np.abs(x - 0.5),
    "bounce": lambda x, _n: np.exp(-3.0 * x) * np.cos(4.0 * np.pi * x),
}


def parse_envelope(
    param_val: float | tuple[str, float] | str | None,
    num_steps: int,
    default_val: float = 0.5,
) -> np.ndarray:
    """
    Parses a parameter value into a 1D numpy array envelope of length num_steps.
    """
    shape, val, is_inverted = _parse_envelope_spec(param_val, default_val)
    if shape == "audio_file":
        return _build_audio_file_envelope(val, num_steps, is_inverted)

    x = np.linspace(0, 1, num_steps)
    generator = _SHAPE_GENERATORS.get(shape)
    curve = generator(x, num_steps) if generator is not None else np.ones(num_steps)
    if is_inverted:
        curve = 1.0 - curve
    return curve * float(val)
