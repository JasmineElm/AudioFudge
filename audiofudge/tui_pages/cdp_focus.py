CONFIG = {
    "title": "Cdp Focus",
    "description": "CDP Focus: Spectral focusing",
    "func": "cdp_focus",
    "params": [
        {
            "choices": ["focus"],
            "default": "focus",
            "help": "Focus mode.",
            "name": "mode",
            "type": "choice",
        },
        {
            "default": 2.0,
            "help": "Intensity of the focus.",
            "max": 10.0,
            "min": 0.1,
            "name": "intensity",
            "type": "float",
        },
        {
            "default": 1024,
            "help": "FFT window size.",
            "max": 8192,
            "min": 256,
            "name": "fft_size",
            "type": "int",
        },
    ],
}
