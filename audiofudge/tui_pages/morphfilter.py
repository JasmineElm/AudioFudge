CONFIG = {
    "title": "Spectral Morphing Filter",
    "description": "Morphs frequency-domain filter curves and filters the input signal.",
    "func": "morph_filter",
    "params": [
        {
            "name": "filter1_file",
            "type": "file",
            "default": "",
            "help": "Optional text file with filter 1 response",
        },
        {
            "name": "filter2_file",
            "type": "file",
            "default": "",
            "help": "Optional text file with filter 2 response",
        },
        {
            "name": "morph",
            "type": "envelope",
            "default": 0.5,
            "help": "Morph index (0 to 1)",
        },
        {
            "name": "depth",
            "type": "float",
            "default": 1.0,
            "help": "Filter depth factor",
        },
        {
            "name": "tilt",
            "type": "float",
            "default": 0.0,
            "help": "Spectral tilt (dB)",
        },
        {
            "name": "fft_size",
            "type": "choice",
            "choices": ["512", "1024", "2048", "4096"],
            "default": "1024",
            "help": "FFT size",
        },
    ],
}
