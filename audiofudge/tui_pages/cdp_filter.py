CONFIG = {
    "title": "Cdp Filter",
    "description": "CDP Filter: Spectral Sweeping Filter",
    "func": "cdp_filter",
    "params": [
        {
            "choices": ["bandpass", "notch"],
            "default": "bandpass",
            "help": "Filter type.",
            "name": "filter_type",
            "type": "choice",
        },
        {
            "default": 200.0,
            "help": "Start Frequency (Hz).",
            "max": 20000.0,
            "min": 20.0,
            "name": "start_hz",
            "type": "float",
        },
        {
            "default": 2000.0,
            "help": "End Frequency (Hz).",
            "max": 20000.0,
            "min": 20.0,
            "name": "end_hz",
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
