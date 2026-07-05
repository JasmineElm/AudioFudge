CONFIG = {
    "title": "Ring Modulator",
    "description": "Ring modulation between input and modulator audio files.",
    "func": "ringmod",
    "params": [
        {
            "name": "modulator_file",
            "type": "file",
            "default": "",
            "param_map": "modulator_path",
            "help": "Modulator audio file",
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
            "help": "Smoothing window",
        },
    ],
}
