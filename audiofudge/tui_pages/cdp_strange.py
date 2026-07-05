CONFIG = {
    "title": "Cdp Strange",
    "description": "CDP Strange: Spectral operations",
    "func": "cdp_strange",
    "params": [
        {
            "choices": ["invert"],
            "default": "invert",
            "help": "Strange mode.",
            "name": "mode",
            "type": "choice",
        },
        {
            "default": 1.0,
            "help": "Dry/wet mix.",
            "max": 1.0,
            "min": 0.0,
            "name": "mix",
            "type": "float",
        },
        {
            "default": 2048,
            "help": "FFT window size.",
            "max": 8192,
            "min": 256,
            "name": "fft_size",
            "type": "int",
        },
    ],
}
