CONFIG = {
    "title": "Percussion",
    "description": "Generalized cepstrum lifter to manipulate phase (e.g. minimum-phase transformation).",
    "func": "percussion",
    "params": [
        {
            "name": "causal_weight",
            "type": "float",
            "default": 2.0,
            "help": "Weight for positive quefrencies (causal part)",
        },
        {
            "name": "anticausal_weight",
            "type": "float",
            "default": 0.0,
            "help": "Weight for negative quefrencies (anticausal part)",
        },
        {
            "name": "dc_weight",
            "type": "float",
            "default": 1.0,
            "help": "Weight for DC quefrency",
        },
        {
            "name": "nyquist_weight",
            "type": "float",
            "default": 1.0,
            "help": "Weight for Nyquist quefrency",
        },
    ],
}
