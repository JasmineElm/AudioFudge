CONFIG = {
    "title": "Feed-Forward Delay (Comb Filter)",
    "description": "Fast vectorized delay line with no feedback. Great for slapback, chorus, and flanging when combined with envelopes.",
    "func": "feedforward_delay",
    "params": [
        {
            "name": "delay_ms",
            "type": "envelope",
            "default": 10.0,
            "help": "Delay time in milliseconds",
        },
        {
            "name": "wet_dry",
            "type": "envelope",
            "default": 0.5,
            "help": "Wet/dry mix (0.0 to 1.0)",
        },
        {
            "name": "normalize",
            "type": "bool",
            "default": False,
            "help": "Peak-normalise output to 0 dB",
        },
    ],
}
