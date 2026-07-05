CONFIG = {
    "title": "bass",
    "description": "A 2nd-order low-shelf filter.",
    "func": "sox_bass",
    "params": [
        {
            "name": "gain_db",
            "type": "envelope",
            "default": 0.0,
            "help": "Low shelf gain in dB",
        },
        {
            "name": "frequency",
            "type": "envelope",
            "default": 100.0,
            "help": "Shelf cutoff frequency in Hz",
        },
        {"name": "q", "type": "envelope", "default": 0.5, "help": "Shelf slope Q"},
    ],
}
