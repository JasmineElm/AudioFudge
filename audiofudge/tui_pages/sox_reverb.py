CONFIG = {
    "title": "reverb",
    "description": "Freeverb-style room reverberation emulator.",
    "func": "sox_reverb",
    "params": [
        {
            "name": "room_size",
            "type": "float",
            "default": 0.5,
            "help": "Room size feedback factor (0.0 to 1.0)",
        },
        {
            "name": "wet_gain",
            "type": "float",
            "default": 0.33,
            "help": "Reverb wet level (0.0 to 1.0)",
        },
        {
            "name": "dry_gain",
            "type": "float",
            "default": 0.5,
            "help": "Dry signal level (0.0 to 1.0)",
        },
    ],
}
