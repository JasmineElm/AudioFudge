CONFIG = {
    "title": "Spectral Combiner",
    "description": "Combines spectral magnitudes of two audio files bin-by-bin.",
    "func": "combine",
    "params": [
        {
            "name": "target_file",
            "type": "file",
            "default": "",
            "param_map": "target_path",
            "help": "Second audio file",
        },
        {
            "name": "mode",
            "type": "choice",
            "choices": ["max", "min", "interleave", "multiply"],
            "default": "max",
            "help": "Combine mode",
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
