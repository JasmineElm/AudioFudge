CONFIG = {
    "title": "noiseprof",
    "description": "Computes noise profile spectrum.",
    "func": "sox_noiseprof",
    "params": [
        {
            "name": "profile_file",
            "type": "string",
            "default": "noise.prof",
            "param_map": "profile_path",
            "help": "Path to write noise profile file",
        }
    ],
}
