CONFIG = {
    "title": "Cdp Morph",
    "description": "CDP Morph: Spectral Cross-Synthesis",
    "func": "cdp_morph",
    "params": [
        {
            "default": "sound2.wav",
            "help": "Second input file path.",
            "name": "in_path2",
            "type": "str",
        },
        {
            "choices": ["linear", "exponential"],
            "default": "linear",
            "help": "Morph interpolation type.",
            "name": "morph_type",
            "type": "choice",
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
