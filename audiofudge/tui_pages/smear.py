CONFIG = {
    "title": "Smear",
    "description": "Apply spectral smearing or freezing.",
    "func": "smear",
    "params": [
        {
            "name": "mode",
            "type": "select",
            "options": ["smear", "freeze"],
            "default": "smear",
            "help": "Smear or freeze mode",
        },
        {
            "name": "decay_time",
            "type": "float",
            "default": 1.0,
            "help": "Decay time in seconds (for smear mode)",
        },
        {
            "name": "dry_apply",
            "type": "select",
            "options": ["none", "subtract", "threshold"],
            "default": "none",
            "help": "Dry application mode",
        },
    ],
}
