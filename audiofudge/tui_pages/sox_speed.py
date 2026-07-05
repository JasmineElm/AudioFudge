CONFIG = {
    "title": "speed",
    "description": "Resamples audio to change speed and pitch.",
    "func": "sox_speed",
    "params": [
        {
            "name": "factor",
            "type": "envelope",
            "default": 1.0,
            "help": "Varispeed resampling factor",
        }
    ],
}
