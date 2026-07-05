CONFIG = {
    "title": "Waveset Distortion",
    "description": "Zero-crossing waveset repeats, omissions, reversals, or fractures.",
    "func": "distort",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["repeat", "omit", "reverse", "fracture"],
            "default": "repeat",
            "help": "Distortion mode",
        },
        {
            "name": "factor",
            "type": "int",
            "default": 2,
            "help": "Distortion integer factor",
        },
    ],
}
