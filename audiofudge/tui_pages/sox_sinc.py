CONFIG = {
    "title": "sinc",
    "description": "Applies a sinc-windowed FIR filter.",
    "func": "sox_sinc",
    "params": [
        {
            "name": "cutoff_l",
            "type": "string",
            "default": "",
            "help": "Lower cutoff frequency in Hz (empty if none)",
        },
        {
            "name": "cutoff_h",
            "type": "string",
            "default": "",
            "help": "Upper cutoff frequency in Hz (empty if none)",
        },
        {
            "name": "taps",
            "type": "float",
            "default": 127.0,
            "param_map": "num_taps",
            "help": "Number of FIR taps",
        },
    ],
}
