CONFIG = {
    "title": "Moog Ladder Filter",
    "description": (
        "4-pole 24 dB/oct resonant lowpass filter with five selectable circuit models "
        "(Krajeski, Huovilainen, Stilson, MusicDSP, Improved). "
        "Based on the MoogLadders C++ reference collection by ddiakopoulos."
    ),
    "func": "moog_ladder",
    "params": [
        {
            "name": "cutoff",
            "type": "envelope",
            "default": 1000.0,
            "help": "Cutoff frequency in Hz (envelope supported for filter sweeps)",
        },
        {
            "name": "resonance",
            "type": "envelope",
            "default": 0.1,
            "help": "Resonance / feedback 0.0 – 1.0 (>1.0 may self-oscillate)",
        },
        {
            "name": "model",
            "type": "choice",
            "choices": [
                "krajeski",
                "huovilainen",
                "stilson",
                "musicdsp",
                "improved",
            ],
            "default": "krajeski",
            "help": "Circuit topology: krajeski (default), huovilainen, stilson, musicdsp, improved",
        },
        {
            "name": "drive",
            "type": "float",
            "default": 1.0,
            "help": "Input drive/gain multiplier – higher values push harder into nonlinear saturation",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Peak-normalise output to 0 dB",
        },
    ],
}
