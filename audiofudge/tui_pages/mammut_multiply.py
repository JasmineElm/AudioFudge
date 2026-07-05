CONFIG = {
    "title": "Multiply",
    "description": "Cross-synthesis of two audio files using full-file global FFT.",
    "func": "mammut_multiply",
    "params": [
        {
            "name": "multiply_file",
            "type": "file",
            "default": "",
            "param_map": "multiply_path",
            "help": "Second audio file to multiply with",
        },
        {
            "name": "mode",
            "type": "choice",
            "choices": ["convolve", "correlate", "fun", "a_b", "phase_amp"],
            "default": "convolve",
            "help": "Multiplication mode",
        },
    ],
}
