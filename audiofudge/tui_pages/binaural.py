CONFIG = {
    "title": "Binaural Spatializer",
    "description": "Spatializes mono files in 3D space using Head-Related Transfer Functions.",
    "func": "binaural",
    "params": [
        {
            "name": "angle",
            "type": "envelope",
            "default": 0.0,
            "help": "Azimuth angle (0 to 360)",
        },
        {
            "name": "elevation",
            "type": "choice",
            "choices": ["elevated", "ear_level", "lowered"],
            "default": "ear_level",
            "help": "Elevation level",
        },
        {
            "name": "trajectory",
            "type": "file",
            "default": "",
            "param_map": "trajectory_path",
            "help": "Optional angle trajectory text file",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": True,
            "help": "Normalize output",
        },
        {
            "name": "earwax",
            "type": "bool",
            "default": False,
            "help": "Apply earwax headphone crosstalk correction filter",
        },
    ],
}
