CONFIG = {
    "title": "Beat Cutter",
    "description": "Subdivides frozen audio segments and loops them with playback speed/scratch position sweeps.",
    "func": "clouds_beatcutter",
    "params": [
        {
            "name": "loop_len_ms",
            "type": "float",
            "default": 1000.0,
            "help": "Total loop segment window length in milliseconds",
        },
        {
            "name": "slice_count",
            "type": "int",
            "default": 8,
            "help": "Number of subdivisions/slices inside the loop",
        },
        {
            "name": "speed",
            "type": "envelope",
            "default": 1.0,
            "help": "Grain playback speed multiplier",
        },
        {
            "name": "reverse",
            "type": "bool",
            "default": False,
            "help": "Play subdivisions backward",
        },
        {
            "name": "scratch",
            "type": "envelope",
            "default": 0.0,
            "help": "Manual scrubbing position sweep (0.0 uses normal speed)",
        },
    ],
}
