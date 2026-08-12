CONFIG = {
    "title": "FlipFreq",
    "description": "Flip and shift frequencies spectrally.",
    "func": "flip_freq",
    "params": [
        {
            "name": "mid_freq",
            "type": "float",
            "default": 2000.0,
            "help": "Center frequency in Hz",
        },
        {
            "name": "shift_freq",
            "type": "float",
            "default": 0.0,
            "help": "Post-flip frequency shift in Hz",
        },
        {
            "name": "flip",
            "type": "bool",
            "default": True,
            "help": "Whether to perform the spectrum flip",
        },
    ],
}
