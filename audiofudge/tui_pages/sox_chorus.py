CONFIG = {
    "title": "chorus",
    "description": "2-voice sweepable delay ensemble effect.",
    "func": "sox_chorus",
    "params": [
        {
            "name": "delay_ms",
            "type": "float",
            "default": 15.0,
            "help": "Base voice delay in ms",
        },
        {
            "name": "depth_ms",
            "type": "float",
            "default": 3.0,
            "help": "Sweep depth in ms",
        },
        {
            "name": "speed",
            "type": "float",
            "default": 0.5,
            "help": "Sweep LFO speed in Hz",
        },
    ],
}
