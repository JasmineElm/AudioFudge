CONFIG = {
    "title": "highpass",
    "description": "A 2nd-order highpass filter with optional cutoff envelope sweep.",
    "func": "sox_highpass",
    "params": [
        {
            "name": "frequency",
            "type": "envelope",
            "default": 1000.0,
            "help": "Cutoff frequency in Hz",
        },
        {
            "name": "q",
            "type": "envelope",
            "default": 0.707,
            "help": "Filter resonance Q",
        },
    ],
}
