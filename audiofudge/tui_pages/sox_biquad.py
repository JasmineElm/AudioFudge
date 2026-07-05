CONFIG = {
    "title": "biquad",
    "description": "General 2nd-order biquad filter with arbitrary coefficients.",
    "func": "sox_biquad",
    "params": [
        {"name": "b0", "type": "float", "default": 1.0, "help": "b0 coefficient"},
        {"name": "b1", "type": "float", "default": 0.0, "help": "b1 coefficient"},
        {"name": "b2", "type": "float", "default": 0.0, "help": "b2 coefficient"},
        {"name": "a0", "type": "float", "default": 1.0, "help": "a0 coefficient"},
        {"name": "a1", "type": "float", "default": 0.0, "help": "a1 coefficient"},
        {"name": "a2", "type": "float", "default": 0.0, "help": "a2 coefficient"},
    ],
}
