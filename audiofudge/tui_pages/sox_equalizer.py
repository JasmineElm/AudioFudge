CONFIG = {
    "title": "equalizer",
    "description": "A 2nd-order peaking equalizer with frequency and gain sweeps.",
    "func": "sox_equalizer",
    "params": [
        {
            "name": "frequency",
            "type": "envelope",
            "default": 1000.0,
            "help": "Center frequency in Hz",
        },
        {"name": "q", "type": "envelope", "default": 1.0, "help": "Bandwidth Q"},
        {
            "name": "gain_db",
            "type": "envelope",
            "default": 0.0,
            "help": "Band gain adjustment in dB",
        },
    ],
}
