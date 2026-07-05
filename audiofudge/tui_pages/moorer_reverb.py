CONFIG = {
    "title": "Moorer Reverb",
    "description": "James A. Moorer's classic 1979 resonant algorithmic plate/room reverb with early reflections tapped delays and parallel comb damping.",
    "func": "moorer_reverb",
    "params": [
        {
            "name": "room_size",
            "type": "float",
            "default": 0.8,
            "help": "Decay rate of late feedback loop (0.1 – 0.99)",
        },
        {
            "name": "damping",
            "type": "float",
            "default": 0.3,
            "help": "HF damping absorption factor (0.0 – 0.8)",
        },
        {
            "name": "wet_dry",
            "type": "float",
            "default": 0.5,
            "help": "Wet/dry mix balance",
        },
        {
            "name": "width",
            "type": "float",
            "default": 1.0,
            "help": "Stereo width scaling factor",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Peak-normalise output",
        },
    ],
}
