CONFIG = {
    "title": "flanger",
    "description": "Short sweepable delay line with feedback.",
    "func": "sox_flanger",
    "params": [
        {
            "name": "delay_ms",
            "type": "float",
            "default": 2.0,
            "help": "Base delay time in ms",
        },
        {
            "name": "depth_ms",
            "type": "float",
            "default": 2.0,
            "help": "Sweep depth in ms",
        },
        {
            "name": "speed",
            "type": "envelope",
            "default": 0.5,
            "help": "Sweep LFO speed in Hz",
        },
        {
            "name": "feedback",
            "type": "float",
            "default": 50.0,
            "help": "Feedback depth percent (0 to 95)",
        },
    ],
}
