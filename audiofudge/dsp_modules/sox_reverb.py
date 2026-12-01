"""DSP module for Sox Reverb."""

import numpy as np

from .io import read_audio, write_audio


def sox_reverb(in_path, out_path, room_size=0.5, wet_gain=0.33, dry_gain=0.5):
    """
    sox: reverb
    Freeverb room acoustics emulator.
    """

    data, sr = read_audio(in_path)
    _nsamples, nchans = data.shape

    out_data = np.zeros_like(data)

    for ch in range(nchans):
        is_left = ch == 0
        x = data[:, ch]

        # Freeverb Comb/Allpass sample counts at 44.1kHz
        if is_left:
            comb_delays = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617]
            allpass_delays = [556, 441, 341, 225]
        else:
            comb_delays = [1139, 1211, 1300, 1379, 1445, 1514, 1580, 1640]
            allpass_delays = [579, 464, 364, 248]

        scale = sr / 44100.0
        comb_delays = [max(1, int(d * scale)) for d in comb_delays]
        allpass_delays = [max(1, int(d * scale)) for d in allpass_delays]

        feedback = room_size * 0.28 + 0.7

        # Comb sum
        comb_sum = np.zeros_like(x)
        for delay in comb_delays:
            y = np.copy(x)
            for i in range(delay, len(x), delay):
                chunk_size = min(delay, len(x) - i)
                y[i : i + chunk_size] += (
                    feedback * y[i - delay : i - delay + chunk_size]
                )
            comb_sum += y

        # Series Allpass
        ap_out = comb_sum
        for delay in allpass_delays:
            ap_feedback = 0.5
            y = -ap_feedback * ap_out
            y[delay:] += ap_out[:-delay]
            for i in range(delay, len(ap_out), delay):
                chunk_size = min(delay, len(ap_out) - i)
                y[i : i + chunk_size] += (
                    ap_feedback * y[i - delay : i - delay + chunk_size]
                )
            ap_out = y

        out_data[:, ch] = x * dry_gain + ap_out * wet_gain

    write_audio(out_path, out_data, sr)
