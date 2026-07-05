CONFIG = {
    "title": "overdrive",
    "description": "Cubic soft-clipping distortion with DC-blocking highpass filter.",
    "func": "sox_overdrive",
    "params": [
        {
            "name": "gain_db",
            "type": "envelope",
            "default": 20.0,
            "help": "Input gain boost in dB",
        },
        {
            "name": "colour",
            "type": "envelope",
            "default": 20.0,
            "help": "Asymmetrical distortion factor",
        },
    ],
}
