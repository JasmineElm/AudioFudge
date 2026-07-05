from typing import Any, Dict


CONFIG: Dict[str, Any] = {
    "title": "Stereo Rotation",
    "description": "Rotates the stereo field by a given angle.",
    "func": "stereo_rotation",
    "params": [
        {
            "name": "angle",
            "type": "envelope",
            "default": 0.0,
            "help": "Rotation angle in degrees (-360 to 360)",
        },
    ],
}
