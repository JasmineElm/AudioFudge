CONFIG = {
    "title": "Spectral Envelope",
    "description": "Extracts the spectral envelope (formants) by low-pass filtering the complex cepstrum.",
    "func": "spectral_envelope",
    "params": [
        {
            "name": "gain_db",
            "type": "float",
            "default": 0.0,
            "help": "Gain adjustment (dB)",
        },
        {
            "name": "invert",
            "type": "bool",
            "default": False,
            "help": "Invert the extracted envelope",
        },
    ],
}
