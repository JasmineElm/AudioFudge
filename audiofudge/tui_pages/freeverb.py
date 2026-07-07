CONFIG = {
    "title": "Freeverb Reverb",
    "description": "Public domain Schroeder/Moorer reverb model by Jezar at Dreampoint.",
    "func": "freeverb",
    "params": [
        {
            "name": "roomsize",
            "type": "float",
            "default": 0.5,
            "help": "Room size factor (0.0 to 1.0)",
        },
        {
            "name": "damp",
            "type": "float",
            "default": 0.5,
            "help": "Damping factor for high frequencies (0.0 to 1.0)",
        },
        {
            "name": "wet",
            "type": "float",
            "default": 0.333,
            "help": "Wet signal level (0.0 to 1.0)",
        },
        {
            "name": "dry",
            "type": "float",
            "default": 0.0,
            "help": "Dry signal level (0.0 to 1.0)",
        },
        {
            "name": "width",
            "type": "float",
            "default": 1.0,
            "help": "Stereo spread width (0.0 to 1.0)",
        },
    ],
}
