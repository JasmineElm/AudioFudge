CONFIG = {
    "title": "Clouds Corrugator",
    "description": "Spectral phase scrambling, amplitude quantization (bitcrushing), and disintegration.",
    "func": "clouds_corrugator",
    "params": [
        {
            "name": "phase_scramble",
            "type": "envelope",
            "default": 0.5,
            "help": "FFT phase scrambling randomization factor (0.0 to 1.0)",
        },
        {
            "name": "bit_crush",
            "type": "int",
            "default": 0,
            "help": "Spectral amplitude quantization depth (0 for bypass, 1 to 16)",
        },
        {
            "name": "fft_size",
            "type": "choice",
            "choices": ["512", "1024", "2048", "4096"],
            "default": "1024",
            "help": "FFT analysis window size in samples",
        },
    ],
}
