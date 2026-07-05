"""DSP module for CDP Morph."""

import numpy as np
import scipy.signal

from .io import read_audio, write_audio
from .librosa_mock import istft, stft
from .utils import normalize_audio


def cdp_morph(
    in_path: str,
    in_path2: str,
    out_path: str,
    morph_type: str = "linear",
    fft_size: int = 2048,
) -> None:
    """
    Spectral morphing between two sounds.

    Args:
        in_path: Path to the first input audio file.
        in_path2: Path to the second input audio file.
        out_path: Path to the output audio file.
        morph_type: Type of interpolation ('linear' or 'exponential').
        fft_size: FFT window size.
    """
    data1, sr1 = read_audio(in_path)
    data2, sr2 = read_audio(in_path2)

    # Resample if needed
    if sr1 != sr2:
        num_samples = int(round(len(data2) * sr1 / sr2))
        if num_samples > 0:
            data2 = scipy.signal.resample(data2, num_samples, axis=0).astype(np.float32)
        sr2 = sr1

    nsamples1, num_chans1 = data1.shape
    nsamples2, num_chans2 = data2.shape

    # We'll use the shorter of the two
    nsamples = min(nsamples1, nsamples2)
    num_chans = min(num_chans1, num_chans2)

    data1 = data1[:nsamples, :num_chans]
    data2 = data2[:nsamples, :num_chans]

    hop_length = fft_size // 4
    out_chans = []

    for ch in range(num_chans):
        x1 = data1[:, ch]
        x2 = data2[:, ch]

        S1 = stft(x1, n_fft=fft_size, hop_length=hop_length)
        S2 = stft(x2, n_fft=fft_size, hop_length=hop_length)

        mag1 = np.abs(S1)
        phase1 = np.angle(S1)

        mag2 = np.abs(S2)
        phase2 = np.angle(S2)

        num_bins, num_frames = mag1.shape

        # Interpolation weights from 0.0 to 1.0 over time
        t = np.linspace(0.0, 1.0, num_frames)

        if morph_type == "exponential":
            # Avoid 0 for exp
            t = (np.exp(t * 3) - 1) / (np.exp(3) - 1)

        mag_out = np.zeros_like(mag1)
        phase_out = np.zeros_like(phase1)

        for frame_idx in range(num_frames):
            w2 = t[frame_idx]
            w1 = 1.0 - w2

            # Interpolate magnitudes
            mag_out[:, frame_idx] = (mag1[:, frame_idx] * w1) + (
                mag2[:, frame_idx] * w2
            )

            # Interpolate phases (this is tricky due to wrapping, a simple linear mix
            # might cause artifacts, but it gives an interesting 'morphing' smearing effect).
            # A better approach is to use the phase of whichever has the larger magnitude,
            # or a complex interpolation. We'll do complex interpolation:

            c1 = mag1[:, frame_idx] * np.exp(1j * phase1[:, frame_idx])
            c2 = mag2[:, frame_idx] * np.exp(1j * phase2[:, frame_idx])
            c_out = (c1 * w1) + (c2 * w2)
            phase_out[:, frame_idx] = np.angle(c_out)

        S_mod = mag_out * np.exp(1j * phase_out)
        out_signal = istft(S_mod, hop_length=hop_length, length=nsamples)
        out_chans.append(out_signal)

    out = np.column_stack(out_chans)

    out = normalize_audio(out)

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr1)
