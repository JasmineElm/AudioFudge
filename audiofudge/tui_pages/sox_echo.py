CONFIG = {
    "title": "echo",
    "description": "Multi-tap feedforward echo delay line.",
    "func": "sox_echo",
    "params": [
        {
            "name": "gain_in",
            "type": "float",
            "default": 0.6,
            "help": "Input gain factor",
        },
        {
            "name": "gain_out",
            "type": "float",
            "default": 0.4,
            "help": "Output mix gain factor",
        },
        {
            "name": "delays",
            "type": "str",
            "default": "200,400",
            "help": "Comma-separated delay times in ms",
        },
        {
            "name": "decays",
            "type": "str",
            "default": "0.5,0.25",
            "help": "Comma-separated tap decays",
        },
    ],
}
