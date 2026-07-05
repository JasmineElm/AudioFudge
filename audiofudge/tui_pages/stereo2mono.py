CONFIG = {
    "title": "Stereo2Mono",
    "description": "Converts stereo audio to mono based on the chosen mode (L, R, or L+R).",
    "func": "stereo2mono",
    "params": [
        {
            "name": "mode",
            "type": "choice",
            "choices": ["L", "R", "L+R"],
            "default": "L+R",
            "help": "Mono extraction mode",
        }
    ],
}
