CONFIG = {
    "title": "Recombine Chunks",
    "description": "Splits the audio into chunks of specified size and recombines them in a random permutation.",
    "func": "recombine",
    "params": [
        {
            "name": "chunk_size_ms",
            "type": "float",
            "default": 500.0,
            "help": "Chunk size in milliseconds",
        },
        {
            "name": "seed",
            "type": "int",
            "default": 42,
            "help": "Random seed for reproducible shuffling (empty or integer)",
        },
        {
            "name": "randomise_chunk_size",
            "type": "bool",
            "default": False,
            "param_map": "randomize_size",
            "help": "Randomise size of each chunk between 50% and 150% of chunk-size",
        },
        {
            "name": "size_seed",
            "type": "int",
            "default": 42,
            "help": "Random seed for reproducible size randomization (empty or integer)",
        },
    ],
}
