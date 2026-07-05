CONFIG = {
    "title": "phaser",
    "description": "Multi-stage series sweep allpass filter phaser.",
    "func": "sox_phaser",
    "params": [
        {
            "name": "speed",
            "type": "envelope",
            "default": 0.5,
            "help": "Sweep LFO speed in Hz",
        },
        {
            "name": "f_min",
            "type": "float",
            "default": 100.0,
            "help": "Minimum sweep frequency in Hz",
        },
        {
            "name": "f_max",
            "type": "float",
            "default": 2000.0,
            "help": "Maximum sweep frequency in Hz",
        },
        {
            "name": "feedback",
            "type": "float",
            "default": 50.0,
            "help": "Feedback depth percent (0 to 95)",
        },
    ],
}
