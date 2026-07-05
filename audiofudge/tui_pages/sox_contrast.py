CONFIG = {
    "title": "contrast",
    "description": "Applies dynamic phase-modulation contrast enhancement.",
    "func": "sox_contrast",
    "params": [
        {
            "name": "contrast",
            "type": "envelope",
            "default": 75.0,
            "help": "Contrast factor (0 to 100)",
        }
    ],
}
