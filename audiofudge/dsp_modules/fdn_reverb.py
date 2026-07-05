"""DSP module for Fdn Reverb."""

import numpy as np
from scipy.linalg import circulant

from .io import read_audio, write_audio
from .utils import normalize_audio


def fdn_reverb(
    in_path,
    out_path,
    t60=1.5,
    damping=0.4,
    wet_dry=0.5,
    normalize=False,
):
    """
    12-channel Feedback Delay Network (FDN) algorithmic reverb.
    Features prime-spaced delay lines, orthogonal circulant feedback mixing matrix,
    asymmetric channel lowpass damping, and output tonal correction.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    delay_lens = np.array(
        [601, 1399, 1747, 2269, 2707, 3089, 3323, 3571, 3911, 4127, 4639, 4999]
    )
    if sr != 44100:
        scale_factor = sr / 44100.0
        delay_lens = np.array([int(round(d * scale_factor)) for d in delay_lens])

    num_delay_lines = len(delay_lens)

    permutation_matrix = circulant(
        np.concatenate((np.array([0, 1]), np.zeros(num_delay_lines - 2)))
    )
    u_vector = np.ones((num_delay_lines, 1))
    feedback_matrix = permutation_matrix - (2.0 / num_delay_lines) * np.matmul(
        u_vector, u_vector.transpose()
    )

    alpha = max(0.01, float(damping))
    t_60 = max(0.1, float(t60))

    element_1 = np.log(10.0) / 4.0
    element_2 = 1.0 - (1.0 / (alpha**2))

    g_coeffs = np.zeros(num_delay_lines)
    p_coeffs = np.zeros(num_delay_lines)
    for i in range(num_delay_lines):
        g_coeffs[i] = 10.0 ** ((-3.0 * delay_lens[i] * (1.0 / sr)) / t_60)
        p_val = element_1 * element_2 * np.log10(g_coeffs[i])
        p_coeffs[i] = max(-0.99, min(0.99, p_val))

    gain_b = np.ones(num_delay_lines)
    gain_c = np.ones((num_delay_lines, 2))
    gain_c[1::2, 0] *= -1.0
    gain_c[2::4, 1] *= -1.0
    gain_c[3::4, 1] *= -1.0

    wet = float(wet_dry)
    dry = 1.0 - wet

    import scipy.signal as signal

    out_data = np.zeros((nsamples, nchans), dtype=np.float64)
    beta = (1.0 - alpha) / (1.0 + alpha)
    K = np.min(delay_lens)
    max_d = np.max(delay_lens)

    for ch in range(nchans):
        ch_in = data[:, ch].astype(np.float64)
        ch_out = np.zeros(nsamples, dtype=np.float64)

        buffers = np.zeros((num_delay_lines, nsamples + max_d), dtype=np.float64)
        damp_zi = [np.zeros(1) for _ in range(num_delay_lines)]
        tonal_state = np.zeros(1)

        for start in range(0, nsamples, K):
            end = min(start + K, nsamples)
            size = end - start

            damped_outputs = np.zeros((num_delay_lines, size), dtype=np.float64)
            for i in range(num_delay_lines):
                D = delay_lens[i]
                d_val = buffers[i, start + max_d - D : end + max_d - D]
                b_lp = [g_coeffs[i] * (1.0 - p_coeffs[i])]
                a_lp = [1.0, -p_coeffs[i]]
                damped, damp_zi[i] = signal.lfilter(b_lp, a_lp, d_val, zi=damp_zi[i])
                damped_outputs[i] = damped

            c_gains = gain_c[:, ch % 2]
            summed_val = np.sum(damped_outputs * c_gains[:, None], axis=0)

            b_highpass = [1.0 / (1.0 - beta), -beta / (1.0 - beta)]
            a_highpass = [1.0]
            out_val, tonal_state = signal.lfilter(
                b_highpass, a_highpass, summed_val, zi=tonal_state
            )
            ch_out[start:end] = out_val

            feedback = np.dot(feedback_matrix, damped_outputs)

            in_val = ch_in[start:end]
            for i in range(num_delay_lines):
                buffers[i, start + max_d : end + max_d] = (
                    in_val * gain_b[i] + feedback[i]
                )

        out_data[:, ch] = ch_out * 0.15

    final_out = np.zeros((nsamples, nchans), dtype=np.float64)
    for ch in range(nchans):
        final_out[:, ch] = data[:, ch] * dry + out_data[:, ch] * wet

    final_out = final_out.astype(np.float32)
    if normalize:
        final_out = normalize_audio(final_out)

    write_audio(out_path, final_out, sr)
