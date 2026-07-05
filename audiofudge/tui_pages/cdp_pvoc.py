CONFIG = {
    "title": "Cdp Pvoc",
    "description": "CDP Phase Vocoder: Spectral extraction",
    "func": "cdp_pvoc",
    "params": [
        {
            "choices": ["extract"],
            "default": "extract",
            "help": "PV mode.",
            "name": "mode",
            "type": "choice",
        },
        {
            "default": 10,
            "help": "Lowest FFT bin to extract.",
            "max": 4096,
            "min": 0,
            "name": "lo_bin",
            "type": "int",
        },
        {
            "default": 100,
            "help": "Highest FFT bin to extract.",
            "max": 4096,
            "min": 1,
            "name": "hi_bin",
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
