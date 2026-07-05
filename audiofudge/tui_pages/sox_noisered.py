CONFIG = {
    "title": "noisered",
    "description": "Reduces noise using spectral subtraction.",
    "func": "sox_noisered",
    "params": [
        {
            "name": "profile_file",
            "type": "file",
            "default": "",
            "param_map": "profile_path",
            "help": "Path to read noise profile file",
        },
        {
            "name": "amount",
            "type": "float",
            "default": 0.5,
            "help": "Noise reduction amount (0.0 to 1.0)",
        },
    ],
}
