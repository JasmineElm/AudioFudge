CONFIG = {
    "title": "Cdp Hilite",
    "description": "CDP Hilite: Spectral highlighting",
    "func": "cdp_hilite",
    "params": [
        {
            "choices": ["trace"],
            "default": "trace",
            "help": "Hilite mode.",
            "name": "mode",
            "type": "choice",
        },
        {
            "default": 10,
            "help": "Number of loudest tracks to retain.",
            "max": 512,
            "min": 1,
            "name": "num_tracks",
            "type": "int",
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
