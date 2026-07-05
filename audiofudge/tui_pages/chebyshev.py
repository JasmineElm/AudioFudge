CONFIG = {
    "title": "Chebyshev Waveshaper",
    "description": "Harmonic distortion using Chebyshev polynomials.",
    "func": "chebyshev",
    "params": [
        {
            "name": "harmonics",
            "type": "str",
            "default": "0,-60,-60,-60,-60,-60",
            "param_map": "harmonics_db",
            "help": "Comma-separated dB values for harmonics",
        },
        {
            "name": "makeup",
            "type": "float",
            "default": 0.0,
            "param_map": "makeup_db",
            "help": "Makeup gain (dB)",
        },
    ],
}
