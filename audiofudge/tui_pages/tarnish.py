CONFIG = {
    "title": "Tarnish",
    "description": "Isolate or remove harmonics dynamically.",
    "func": "tarnish",
    "params": [
        {
            "name": "lo_freq",
            "type": "float",
            "default": 100.0,
            "help": "Lower frequency bound in Hz",
        },
        {
            "name": "hi_freq",
            "type": "float",
            "default": 3000.0,
            "help": "Upper frequency bound in Hz",
        },
        {
            "name": "mode",
            "type": "select",
            "options": ["overtones", "all"],
            "default": "overtones",
            "help": "Isolate overtones or all harmonics",
        },
        {
            "name": "residual",
            "type": "bool",
            "default": False,
            "help": "Return the removed parts instead",
        },
        {
            "name": "min_phase",
            "type": "bool",
            "default": True,
            "help": "Use minimum-phase reconstruction",
        },
    ],
}
