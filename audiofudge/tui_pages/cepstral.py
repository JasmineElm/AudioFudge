CONFIG = {
    "title": "Cepstral Liftering",
    "description": "Apply real cepstrum liftering for formants or pitch extraction.",
    "func": "cepstral_liftering",
    "params": [
        {
            "name": "action",
            "type": "select",
            "options": ["formants", "pitch"],
            "default": "formants",
            "help": "Liftering action: formants (envelope) or pitch (fine-structure)",
        },
        {
            "name": "lifter_cutoff",
            "type": "int",
            "default": 50,
            "help": "Cutoff in quefrency bins",
        },
    ],
}
