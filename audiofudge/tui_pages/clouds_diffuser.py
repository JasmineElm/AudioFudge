CONFIG = {
    "title": "Clouds Diffuser",
    "description": "Cascaded series of prime-scaled all-pass filters to smear and soften audio transients.",
    "func": "clouds_diffuser",
    "params": [
        {
            "name": "size",
            "type": "int",
            "default": 4,
            "help": "Number of all-pass stages in series cascade (1 to 8)",
        },
        {
            "name": "coefficient",
            "type": "envelope",
            "default": 0.5,
            "help": "All-pass reflection feedback coefficient",
        },
        {
            "name": "delay_ms",
            "type": "envelope",
            "default": 10.0,
            "help": "Base delay time in milliseconds for the first stage",
        },
    ],
}
