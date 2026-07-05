CONFIG = {
    "title": "Decimator",
    "description": "Bitcrusher and downsampler with fractional bit depths.",
    "func": "decimate",
    "params": [
        {
            "name": "depth",
            "type": "float",
            "default": 16.0,
            "help": "Bit depth (1 to 24)",
        },
        {
            "name": "folds",
            "type": "float",
            "default": 0.0,
            "help": "Downsampling folds (0 to 8)",
        },
    ],
}
