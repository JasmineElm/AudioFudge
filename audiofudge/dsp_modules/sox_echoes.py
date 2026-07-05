"""DSP module for Sox Echoes."""

import numpy as np

from .io import read_audio, write_audio


def sox_echoes(
    in_path, out_path, gain_in=0.6, gain_out=0.4, delays="200,400", decays="0.5,0.25"
):
    """
    sox: echoes
    Cascaded delay line echoes.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    delay_list = [float(x.strip()) for x in str(delays).split(",") if x.strip()]
    decay_list = [float(x.strip()) for x in str(decays).split(",") if x.strip()]
    num_delays = min(len(delay_list), len(decay_list))

    if num_delays == 0:
        write_audio(out_path, data * gain_in * gain_out, sr)
        return

    delay_samples = [int((d / 1000.0) * sr) for d in delay_list[:num_delays]]
    sum_samples = sum(delay_samples)

    delay_bufs = [np.zeros((d_s, nchans), dtype=np.float32) for d_s in delay_samples]
    ptrs = [0] * num_delays

    out_samples = nsamples + sum_samples
    out_data = np.zeros((out_samples, nchans), dtype=np.float32)

    for n in range(out_samples):
        for ch in range(nchans):
            d_in = data[n, ch] if n < nsamples else 0.0
            d_out = d_in * gain_in

            for j in range(num_delays):
                d_out += delay_bufs[j][ptrs[j], ch] * decay_list[j]

            out_data[n, ch] = d_out * gain_out

            prev_vals = [delay_bufs[j][ptrs[j], ch] for j in range(num_delays)]

            for j in range(num_delays):
                if j == 0:
                    next_val = d_in
                else:
                    next_val = prev_vals[j - 1] + d_in
                delay_bufs[j][ptrs[j], ch] = next_val

        for j in range(num_delays):
            ptrs[j] = (ptrs[j] + 1) % delay_samples[j]

    write_audio(out_path, out_data, sr)
