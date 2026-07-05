CONFIG = {
    "title": "CDP Pitch",
    "description": "Transposes the pitch of the audio using a time-domain granular approach.",
    "func": "cdp_pitch",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["transp"],
            "default": "transp",
            "help": "Pitch mode",
        },
        {
            "name": "semitones",
            "type": "float",
            "default": 2.0,
            "help": "Pitch shift in semitones",
        },
        {
            "name": "grain_size_ms",
            "type": "float",
            "default": 30.0,
            "help": "Grain size in ms",
        },
    ],
}
