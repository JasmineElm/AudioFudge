CONFIG = {
    "title": "Spectral Convolve",
    "description": "Performs convolution along the frequency axis of the STFT.",
    "func": "spectral_convolve",
    "params": [
        {
            "name": "modulator_path",
            "type": "file",
            "default": "",
            "help": "Modulator input WAV file",
        },
        {
            "name": "mode",
            "type": "choice",
            "choices": ["circular", "expand", "multiply"],
            "default": "circular",
            "help": "Convolution mode",
        },
    ],
}
