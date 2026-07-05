"""DSP module for Clouds Corrugator."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def clouds_corrugator(
    in_path, out_path, phase_scramble=0.5, bit_crush=0, fft_size=1024
):
    """
    Mutable Instruments Clouds Spectral Phase Corrugator.
    Decomposes signal to frequency domain, scrambles phase and quantizes amplitudes,
    re-synthesizing via overlap-add IFFT.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    # Phase scramble envelope
    scramble_env = parse_envelope(phase_scramble, nsamples, default_val=0.5)

    hop_size = fft_size // 4
    win = np.hanning(fft_size)

    out_buffer = np.zeros((nsamples + fft_size, nchans), dtype=np.float32)

    num_blocks = (nsamples - fft_size) // hop_size + 1

    for b in range(num_blocks):
        start_samp = b * hop_size
        end_samp = start_samp + fft_size

        scr_amount = scramble_env[start_samp]

        for ch in range(nchans):
            chunk = data[start_samp:end_samp, ch] * win

            spectrum = np.fft.rfft(chunk)
            mags = np.abs(spectrum)
            phases = np.angle(spectrum)

            if scr_amount > 0.0:
                random_phase = (
                    (np.random.rand(len(phases)) - 0.5) * 2.0 * np.pi * scr_amount
                )
                phases += random_phase

            if bit_crush > 0:
                max_mag = np.max(mags)
                if max_mag > 1e-8:
                    mags_norm = mags / max_mag
                    steps = 2**bit_crush
                    mags_norm = np.round(mags_norm * steps) / steps
                    mags = mags_norm * max_mag

            new_spec = mags * np.exp(1j * phases)
            res = np.fft.irfft(new_spec, n=fft_size)

            out_buffer[start_samp:end_samp, ch] += res * win

    final_out = out_buffer[:nsamples]
    final_out = np.clip(final_out, -1.0, 1.0)
    write_audio(out_path, final_out, sr)
