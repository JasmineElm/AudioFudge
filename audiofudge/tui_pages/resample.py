CONFIG = {
    "title": "Resample",
    "description": "Resamples the audio file to a new target sample rate and/or converts its bit depth.",
    "func": "resample",
    "params": [
        {
            "name": "target_sr",
            "type": "int",
            "default": 44100,
            "help": "Target sample rate (Hz)",
        },
        {
            "name": "bit_depth",
            "type": "choice",
            "choices": ["8", "16", "24", "32"],
            "default": "16",
            "help": "Target bit depth (bits)",
        },
    ],
}
