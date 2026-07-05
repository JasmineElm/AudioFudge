CONFIG = {
    "title": "Fracture File",
    "description": "Splits an audio file into multiple uniquely named padded outputs based on length, a silence threshold, or voice activity detection (VAD).",
    "func": "fracture",
    "params": [
        {
            "name": "split_by",
            "type": "choice",
            "choices": ["length", "threshold", "vad"],
            "default": "length",
            "help": "Split mode: by fixed length, silence threshold, or VAD",
        },
        {
            "name": "length_ms",
            "type": "envelope",
            "default": 1000.0,
            "help": "Chunk length in milliseconds (or percent of file duration when Percent is enabled)",
        },
        {
            "name": "percent",
            "type": "bool",
            "default": False,
            "help": "Treat Length as a percentage of the input file duration",
        },
        {
            "name": "threshold_db",
            "type": "float",
            "default": -40.0,
            "help": "Silence or VAD threshold in dB",
        },
        {
            "name": "start_time",
            "type": "float",
            "default": 0.0,
            "help": "Start time in seconds to pre-trim the audio",
        },
        {
            "name": "duration",
            "type": "float",
            "default": 0.0,
            "help": "Duration in seconds to pre-trim the audio (0.0 for entire file)",
        },
    ],
}
