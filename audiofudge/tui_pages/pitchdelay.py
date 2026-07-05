CONFIG = {
    "title": "Pitch-Shifting Delay",
    "description": "Time-domain pitch shifting using dual-tap crossfading delay lines.",
    "func": "pitch_delay",
    "params": [
        {
            "name": "time",
            "type": "float",
            "default": 300.0,
            "param_map": "time_ms",
            "help": "Base delay time (ms)",
        },
        {
            "name": "shift",
            "type": "float",
            "default": 0.0,
            "help": "Pitch shift in semitones",
        },
        {
            "name": "feedback",
            "type": "float",
            "default": 50.0,
            "param_map": "feedback_pct",
            "help": "Feedback percentage",
        },
        {
            "name": "loop_depth",
            "type": "float",
            "default": 25.0,
            "param_map": "loop_depth_pct",
            "help": "Loop size percentage",
        },
    ],
}
