CONFIG = {
    "title": "Multiband Distortion",
    "description": "Multiband saturator waveshaper splitting the signal into Low, Mid, High crossover bands and distorting them independently.",
    "func": "multiband_distortion",
    "params": [
        {
            "name": "freq1",
            "type": "float",
            "default": 150.0,
            "help": "Low-to-Mid crossover split in Hz",
        },
        {
            "name": "freq2",
            "type": "float",
            "default": 2500.0,
            "help": "Mid-to-High crossover split in Hz",
        },
        {
            "name": "drive_low",
            "type": "float",
            "default": 1.0,
            "help": "Drive multiplier for Low band",
        },
        {
            "name": "drive_mid",
            "type": "float",
            "default": 1.0,
            "help": "Drive multiplier for Mid band",
        },
        {
            "name": "drive_high",
            "type": "float",
            "default": 1.0,
            "help": "Drive multiplier for High band",
        },
        {
            "name": "wet_dry",
            "type": "float",
            "default": 0.5,
            "help": "Wet/dry mix balance",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Peak-normalise output to 0 dB",
        },
    ],
}
