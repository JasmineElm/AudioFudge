CONFIG = {
    "title": "Contrast",
    "description": "Exaggerates the differences between spectral peaks and valleys.",
    "func": "contrast",
    "params": [
        {
            "name": "contrast_db",
            "type": "float",
            "default": 24.0,
            "help": "Strength of contrast exaggeration (dB)",
        },
        {
            "name": "max_boost_db",
            "type": "float",
            "default": 36.0,
            "help": "Maximum allowed gain boost (dB)",
        },
    ],
}
