CONFIG = {
    "title": "Tape Delay",
    "description": "Vintage analog tape delay emulator with slow periodic LFO wow speed drifts and rapid mechanical motor speed flutter.",
    "func": "tape_delay",
    "params": [
        {
            "name": "time_ms",
            "type": "float",
            "default": 300.0,
            "help": "Base delay time in milliseconds",
        },
        {
            "name": "feedback",
            "type": "float",
            "default": 40.0,
            "param_map": "feedback_pct",
            "help": "Feedback percentage (0.0 – 99.0)",
        },
        {
            "name": "wow_rate",
            "type": "float",
            "default": 1.0,
            "help": "Wow LFO frequency in Hz",
        },
        {
            "name": "wow_depth",
            "type": "float",
            "default": 2.0,
            "help": "Wow sweep depth in milliseconds",
        },
        {
            "name": "flutter_rate",
            "type": "float",
            "default": 15.0,
            "help": "Flutter frequency in Hz",
        },
        {
            "name": "flutter_depth",
            "type": "float",
            "default": 0.5,
            "help": "Flutter sweep depth in milliseconds",
        },
        {
            "name": "damping",
            "type": "float",
            "default": 0.3,
            "help": "HF feedback damping (0.0 – 0.9)",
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
