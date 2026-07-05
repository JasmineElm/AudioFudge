"""DSP module for Sox Echo."""

import numpy as np

from .io import read_audio, write_audio


def sox_echo(
    in_path, out_path, gain_in=0.6, gain_out=0.4, delays="200,400", decays="0.5,0.25"
):
    """
    sox: echo
    A multi-tap delay line.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    delay_list = [float(x.strip()) for x in str(delays).split(",") if x.strip()]
    decay_list = [float(x.strip()) for x in str(decays).split(",") if x.strip()]

    num_taps = min(len(delay_list), len(decay_list))
    if num_taps == 0:
        write_audio(out_path, data * gain_in, sr)
        return

    delay_samples = [int((d / 1000.0) * sr) for d in delay_list[:num_taps]]
    max_d = max(delay_samples)

    out_samples = nsamples + max_d
    out_data = np.zeros((out_samples, nchans), dtype=np.float32)
    out_data[:nsamples, :] = data * gain_in

    for delay_s, decay in zip(delay_samples, decay_list[:num_taps]):
        if delay_s > 0:
            out_data[delay_s : delay_s + nsamples, :] += data * gain_in * decay

    out_data *= gain_out
    write_audio(out_path, out_data, sr)
