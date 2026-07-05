CONFIG = {
    "title": "Stitch Files",
    "description": "Stitches two audio files together sequentially. If sample rates or bit depths differ, resamples the lowest to match.",
    "func": "stitch",
    "params": [
        {
            "name": "file_b",
            "type": "file",
            "default": "",
            "param_map": "in_path_b",
            "help": "Second audio file to stitch",
        },
        {
            "name": "target_sr",
            "type": "str",
            "default": "",
            "help": "Target sample rate in Hz (empty to use highest of the two)",
        },
        {
            "name": "target_bit_depth",
            "type": "choice",
            "choices": ["highest", "8", "16", "24", "32"],
            "default": "highest",
            "help": "Target bit depth",
        },
        {
            "name": "fade_ms",
            "type": "float",
            "default": 0.0,
            "help": "Crossfade duration in milliseconds (0.0 for none)",
        },
        {
            "name": "fade_type",
            "type": "choice",
            "choices": ["triangular", "cosine_2", "cosine_4"],
            "default": "cosine_2",
            "help": "Crossfade curve shape",
        },
    ],
}
