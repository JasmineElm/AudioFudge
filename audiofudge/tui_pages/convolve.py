CONFIG = {
    "title": "Spectral Convolution",
    "description": "Convolves input with a filter/impulse response in the spectral domain.",
    "func": "convolve",
    "params": [
        {
            "name": "filter_file",
            "type": "file",
            "default": "",
            "param_map": "filter_path",
            "help": "Filter/impulse audio file",
        },
        {
            "name": "window_type",
            "type": "choice",
            "choices": [
                "hamming",
                "vonhann",
                "kaiser",
                "ramp",
                "rectangle",
                "sinc",
                "triangle",
            ],
            "default": "rectangle",
            "help": "Filter window type",
        },
        {
            "name": "brighten",
            "type": "bool",
            "default": False,
            "help": "Apply +6dB/octave high-pass",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": True,
            "help": "Normalize output",
        },
        {
            "name": "knots",
            "type": "string",
            "default": "",
            "help": "Cubic spline knots (e.g. '20:-10,1000:0,20000:-6' or path to file)",
        },
        {
            "name": "num_taps",
            "type": "float",
            "default": 2047,
            "help": "FIR filter taps for knots generation",
        },
    ],
}
