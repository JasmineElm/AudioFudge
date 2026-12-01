from __future__ import annotations

from typing import Any


def run_autofudge_tui(
    in_path: str,
    out_path: str,
    allow_distortion: bool = True,
    allow_dynamics: bool = True,
    allow_filters: bool = True,
    allow_granular: bool = True,
    allow_delay: bool = True,
    allow_reverb: bool = True,
    allow_modulation: bool = True,
    allow_pitch_time: bool = True,
    allow_spatial: bool = True,
    allow_spectral: bool = True,
    steps: int = 0,
    min_fx: int = 1,
    max_fx: int = 4,
    seed: int | None = None,
    enable_fracture: bool = False,
    stitch_mode: str = "sequence",
    split_by: str = "random",
    length_ms: Any = 1000.0,
    percent: bool = False,
    threshold_db: float = -40.0,
    start_time: float = 0.0,
    duration: float = 0.0,
) -> None:
    """Run AutoFudge from the TUI without importing it at module load time."""
    from .. import autofudge as autofudge_module

    allowed_categories = []
    if allow_distortion:
        allowed_categories.append("Distortion")
    if allow_dynamics:
        allowed_categories.append("Dynamics")
    if allow_filters:
        allowed_categories.append("Filters")
    if allow_granular:
        allowed_categories.append("Granular")
    if allow_delay:
        allowed_categories.append("Delay")
    if allow_reverb:
        allowed_categories.append("Reverb")
    if allow_modulation:
        allowed_categories.append("Modulation")
    if allow_pitch_time:
        allowed_categories.append("Pitch & Time")
    if allow_spatial:
        allowed_categories.append("Spatial")
    if allow_spectral:
        allowed_categories.append("Spectral")

    steps_opt: int | None = None if steps in (None, 0) else int(steps)
    min_fx = int(min_fx)
    max_fx = int(max_fx)

    if seed == 0:
        seed = None

    if isinstance(length_ms, tuple):
        if length_ms[0] == "none":
            length_ms_str = str(length_ms[1])
        else:
            length_ms_str = f"{length_ms[0]}:{length_ms[1]}"
    else:
        length_ms_str = str(length_ms)

    autofudge_module.main(
        input_path=in_path,
        output_path=out_path,
        allowed_categories=allowed_categories,
        steps=steps_opt,
        min_fx=min_fx,
        max_fx=max_fx,
        seed=seed,
        enable_fracture=enable_fracture,
        stitch_mode=stitch_mode,
        split_by=split_by,
        length_ms=length_ms_str,
        percent=percent,
        threshold_db=threshold_db,
        start_time=start_time,
        duration=duration,
    )


CONFIG: dict[str, Any] = {
    "title": "AutoFudge",
    "description": "Random multi-step DSP pipeline with optional fracture-and-stitch workflow.",
    "func": run_autofudge_tui,
    "params": [
        {
            "name": "allow_distortion",
            "type": "bool",
            "default": True,
            "help": "Allow Distortion effects",
        },
        {
            "name": "allow_dynamics",
            "type": "bool",
            "default": True,
            "help": "Allow Dynamics effects",
        },
        {
            "name": "allow_filters",
            "type": "bool",
            "default": True,
            "help": "Allow Filters",
        },
        {
            "name": "allow_granular",
            "type": "bool",
            "default": True,
            "help": "Allow Granular effects",
        },
        {
            "name": "allow_delay",
            "type": "bool",
            "default": True,
            "help": "Allow Delay effects",
        },
        {
            "name": "allow_reverb",
            "type": "bool",
            "default": True,
            "help": "Allow Reverb effects",
        },
        {
            "name": "allow_modulation",
            "type": "bool",
            "default": True,
            "help": "Allow Modulation effects",
        },
        {
            "name": "allow_pitch_time",
            "type": "bool",
            "default": True,
            "help": "Allow Pitch & Time effects",
        },
        {
            "name": "allow_spatial",
            "type": "bool",
            "default": True,
            "help": "Allow Spatial effects",
        },
        {
            "name": "allow_spectral",
            "type": "bool",
            "default": True,
            "help": "Allow Spectral effects",
        },
        {
            "name": "steps",
            "type": "int",
            "default": 0,
            "help": "Fixed number of random steps (0 uses min/max range)",
        },
        {
            "name": "min_fx",
            "type": "int",
            "default": 1,
            "help": "Minimum number of random effects",
        },
        {
            "name": "max_fx",
            "type": "int",
            "default": 4,
            "help": "Maximum number of random effects",
        },
        {
            "name": "seed",
            "type": "int",
            "default": 0,
            "help": "Random seed (0 for non-deterministic)",
        },
        {
            "name": "fracture",
            "type": "bool",
            "default": False,
            "param_map": "enable_fracture",
            "help": "Split input into chunks, process each, then stitch",
        },
        {
            "name": "stitch_mode",
            "type": "choice",
            "choices": ["sequence", "arbitrary", "reverse", "outside-in", "inside-out"],
            "default": "sequence",
            "help": "How to stitch chunks when fracture is enabled",
        },
        {
            "name": "split_by",
            "type": "choice",
            "choices": ["length", "threshold", "vad", "random"],
            "default": "random",
            "help": "How to split chunks when fracture is enabled",
        },
        {
            "name": "length_ms",
            "type": "envelope",
            "default": 1000.0,
            "help": "Chunk length in milliseconds (when split_by is length)",
        },
        {
            "name": "percent",
            "type": "bool",
            "default": False,
            "help": "Treat Length as a percentage of input file duration",
        },
        {
            "name": "threshold_db",
            "type": "float",
            "default": -40.0,
            "help": "Silence or VAD threshold in dB",
        },
        {
            "name": "start_time",
            "type": "float",
            "default": 0.0,
            "help": "Start time in seconds to pre-trim the audio",
        },
        {
            "name": "duration",
            "type": "float",
            "default": 0.0,
            "help": "Duration in seconds to pre-trim the audio (0.0 for entire file)",
        },
    ],
}
