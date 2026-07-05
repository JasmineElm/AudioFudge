CONFIG = {
    "title": "treble",
    "description": "A 2nd-order high-shelf filter.",
    "func": "sox_treble",
    "params": [
        {
            "name": "gain_db",
            "type": "envelope",
            "default": 0.0,
            "help": "High shelf gain in dB",
        },
        {
            "name": "frequency",
            "type": "envelope",
            "default": 3000.0,
            "help": "Shelf cutoff frequency in Hz",
        },
        {"name": "q", "type": "envelope", "default": 0.5, "help": "Shelf slope Q"},
    ],
}
