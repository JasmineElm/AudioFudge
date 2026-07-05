CONFIG = {
    "title": "Stereo Width",
    "description": "Adjusts the stereo width using Mid/Side processing.",
    "func": "stereo_width",
    "params": [
        {
            "name": "width",
            "type": "envelope",
            "default": 1.0,
            "help": "Stereo width factor (0.0=Mono, 1.0=Original, >1.0=Expanded)",
        }
    ],
}
