CONFIG = {
    "title": "Formant Shifter",
    "description": "Shifts spectral formants independently of pitch via cepstral envelopes.",
    "func": "formants",
    "params": [
        {
            "name": "shift",
            "type": "envelope",
            "default": 1.0,
            "help": "Formant shift factor",
        },
        {
            "name": "lifter",
            "type": "int",
            "default": 30,
            "param_map": "lifter_coeff",
            "help": "Lifter coefficient count",
        },
        {
            "name": "fft_size",
            "type": "choice",
            "choices": ["512", "1024", "2048", "4096"],
            "default": "2048",
            "help": "FFT size",
        },
    ],
}
