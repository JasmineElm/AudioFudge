CONFIG = {
    "title": "Granular Synthesis",
    "description": "Construct sound from overlapping micro-grains of audio.",
    "func": "granular_synth",
    "params": [
        {
            "name": "grain_length_ms",
            "type": "envelope",
            "default": 50.0,
            "help": "Grain length in ms",
        },
        {
            "name": "density",
            "type": "envelope",
            "default": 20.0,
            "help": "Grains per second",
        },
        {
            "name": "jitter_ms",
            "type": "envelope",
            "default": 0.0,
            "help": "Random grain position variation in ms",
        },
        {
            "name": "position_distribution",
            "type": "choice",
            "default": "uniform",
            "choices": ["uniform", "gaussian"],
            "help": "Jitter distribution shape",
        },
        {
            "name": "pitch_range",
            "type": "envelope",
            "default": 0.0,
            "help": "Random pitch shift range in semitones",
        },
        {
            "name": "time_stretch",
            "type": "envelope",
            "default": 1.0,
            "help": "Time stretch factor (1.0 = normal, >1.0 = slow down)",
        },
        {
            "name": "reverse_prob",
            "type": "envelope",
            "default": 0.0,
            "help": "Probability of reversing a grain (0.0 to 1.0)",
        },
        {
            "name": "pan_spread",
            "type": "envelope",
            "default": 0.0,
            "help": "Stereo width panning (0.0 to 1.0)",
        },
        {
            "name": "output_length_s",
            "type": "float",
            "default": 0.0,
            "help": "Force output length in seconds (0.0 = auto)",
        },
        {
            "name": "cross_correlation",
            "type": "bool",
            "default": False,
            "help": "Enable zero-crossing alignment to reduce phasing",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Peak-normalise output to 0 dB",
        },
    ],
}
