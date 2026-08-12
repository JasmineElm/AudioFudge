CONFIG = {
    "title": "Mindmachine",
    "description": "Morph two audio signals together by interleaving their cepstra.",
    "func": "mindmachine",
    "params": [
        {
            "name": "in_path2",
            "type": "file",
            "default": "",
            "help": "Second input file for cross-synthesis",
        },
        {
            "name": "angle",
            "type": "float",
            "default": 25.0,
            "help": "Shift angle in percent (0-100)",
        },
    ],
}
