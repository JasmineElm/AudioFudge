CONFIG = {
    "title": "FDN Reverb",
    "description": "12-channel Feedback Delay Network (FDN) reverb with circulant feedback mixing and lowpass damping.",
    "func": "fdn_reverb",
    "params": [
        {
            "name": "t60",
            "type": "float",
            "default": 1.5,
            "help": "Decay time in seconds to reach -60 dB",
        },
        {
            "name": "damping",
            "type": "float",
            "default": 0.4,
            "help": "HF loop damping factor (0.01 – 0.99)",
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
            "help": "Peak-normalise output",
        },
    ],
}
