CONFIG = {
    "title": "Zoom",
    "description": "Spectral cropping and decimation (shifts pitch up and time compresses).",
    "func": "zoom",
    "params": [
        {
            "name": "factor",
            "type": "choice",
            "choices": ["2", "4", "8", "16"],
            "default": "4",
            "help": "Zoom factor",
        },
        {
            "name": "target_freq",
            "type": "float",
            "default": 16000.0,
            "help": "Frequency to center the zoom on",
        },
    ],
}
