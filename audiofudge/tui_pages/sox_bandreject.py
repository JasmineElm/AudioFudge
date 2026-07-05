CONFIG = {
    "title": "bandreject",
    "description": "A 2nd-order notch/bandreject filter.",
    "func": "sox_bandreject",
    "params": [
        {
            "name": "frequency",
            "type": "envelope",
            "default": 1000.0,
            "help": "Cutoff frequency in Hz",
        },
        {"name": "q", "type": "envelope", "default": 0.707, "help": "Filter Q"},
    ],
}
