CONFIG = {
    "title": "Spectral Blurring",
    "description": "Smooths and time-averages spectral magnitudes to smear sounds.",
    "func": "blur",
    "params": [
        {
            "name": "blur",
            "type": "envelope",
            "default": 0.95,
            "param_map": "blur_factor",
            "help": "Blur factor (0 to 1)",
        },
        {
            "name": "fft_size",
            "type": "choice",
            "choices": ["512", "1024", "2048", "4096"],
            "default": "1024",
            "help": "FFT size",
        },
        {"name": "overlap", "type": "int", "default": 4, "help": "Overlap factor"},
    ],
}
