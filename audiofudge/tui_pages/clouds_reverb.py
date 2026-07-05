CONFIG = {
    "title": "Clouds Reverb",
    "description": "Lush plate-class feedback delay network (FDN) diffuser reverb with LFO-modulated delay lines.",
    "func": "clouds_reverb",
    "params": [
        {
            "name": "room_size",
            "type": "envelope",
            "default": 0.5,
            "help": "Feedback loop decay rate (0.0 to 1.0)",
        },
        {
            "name": "damping",
            "type": "envelope",
            "default": 0.5,
            "help": "High frequency damping/absorption (0.0 to 1.0)",
        },
        {
            "name": "diffusion",
            "type": "envelope",
            "default": 0.625,
            "help": "Allpass filter coefficients (0.0 to 1.0)",
        },
        {
            "name": "lfo_rate",
            "type": "float",
            "default": 1.0,
            "help": "Modulation LFO sweep speed multiplier",
        },
        {
            "name": "wet_dry",
            "type": "float",
            "default": 0.5,
            "help": "Wet/Dry signal balance (0.0 to 1.0)",
        },
    ],
}
