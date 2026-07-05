CONFIG = {
    "title": "echoes",
    "description": "Cascaded series echoes delay line.",
    "func": "sox_echoes",
    "params": [
        {
            "name": "gain_in",
            "type": "float",
            "default": 0.6,
            "help": "Input gain multiplier",
        },
        {
            "name": "gain_out",
            "type": "float",
            "default": 0.4,
            "help": "Output gain multiplier",
        },
        {
            "name": "delays",
            "type": "string",
            "default": "200,400",
            "help": "Comma-separated delay times in ms",
        },
        {
            "name": "decays",
            "type": "string",
            "default": "0.5,0.25",
            "help": "Comma-separated decays",
        },
    ],
}
