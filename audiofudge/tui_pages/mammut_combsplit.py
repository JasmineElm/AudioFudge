CONFIG = {
    "title": "Comb Splitter",
    "description": "Splits the spectrum of the audio file into multiple files using a comb pattern.",
    "func": "mammut_combsplit",
    "params": [
        {
            "name": "block_size",
            "type": "int",
            "default": 99,
            "help": "Comb block size in bins",
        },
        {
            "name": "num_files",
            "type": "int",
            "default": 10,
            "help": "Number of split output files",
        },
    ],
}
