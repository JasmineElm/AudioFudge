CONFIG = {
    "title": "Texture Generator",
    "description": "Granular cloud generator scattering random grains from input.",
    "func": "texture",
    "params": [
        {
            "name": "density",
            "type": "float",
            "default": 20.0,
            "help": "Grains per second",
        },
        {
            "name": "grain_dur",
            "type": "float",
            "default": 0.1,
            "help": "Grain duration in seconds",
        },
        {
            "name": "dur",
            "type": "float",
            "default": 5.0,
            "help": "Total duration in seconds",
        },
        {
            "name": "pitch_shift",
            "type": "float",
            "default": 0.0,
            "help": "Grain pitch shift",
        },
        {
            "name": "pitch_var",
            "type": "float",
            "default": 0.0,
            "help": "Pitch shift variation",
        },
        {
            "name": "pan_var",
            "type": "float",
            "default": 0.5,
            "help": "Panning variation (0 to 1)",
        },
    ],
}
