CONFIG = {
    "title": "Mono to Stereo (Pseudo-Stereo)",
    "description": "Creates a synthetic, wide stereo image from a mono source by modulating amplitude differentially across frequency bands.",
    "func": "mono2stereo",
    "params": [
        {
            "name": "hi_depth_db",
            "type": "float",
            "default": 7.5,
            "help": "High freq stereo depth (dB)",
        },
        {
            "name": "lo_depth_db",
            "type": "float",
            "default": 3.0,
            "help": "Low freq stereo depth (dB)",
        },
        {
            "name": "bandwidth_hz",
            "type": "float",
            "default": 92.0,
            "help": "Bandwidth control for alternating panning",
        },
        {
            "name": "phase_mod",
            "type": "bool",
            "default": True,
            "help": "Enable LFO phase motion",
        },
        {
            "name": "phase_mod_freq",
            "type": "float",
            "default": 0.66,
            "help": "LFO frequency in Hz",
        },
        {
            "name": "gain_db",
            "type": "float",
            "default": 0.0,
            "help": "Total gain adjustment (dB)",
        },
    ],
}
