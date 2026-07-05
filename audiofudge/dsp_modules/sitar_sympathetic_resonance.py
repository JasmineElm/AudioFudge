"""DSP module for Sitar Sympathetic Resonance."""

import numpy as np
import scipy.signal
from . import librosa_mock as librosa
from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _get_resonant_freqs(resonant_freqs):
    if resonant_freqs is None or resonant_freqs == "None":
        freqs = []
        base_freqs = [110, 220, 330, 440, 550, 660, 770, 880]
        for base in base_freqs:
            for octave in [1, 2, 4, 8]:
                freqs.append(base * octave)
        return freqs
    if isinstance(resonant_freqs, str):
        return [float(f.strip()) for f in resonant_freqs.split(",")]
    return resonant_freqs


def _calculate_alpha(decay, sample_rate):
    if decay > 0:
        return 0.001 ** (1.0 / max(1, int(decay * sample_rate)))
    return 0.0


def _compute_envelope(num_frames, pitches, voiced_flag, rms, res_midi, threshold):
    amp_env_frames = np.zeros(num_frames)
    for idx in range(num_frames):
        pitch_hz = (
            pitches[idx] if voiced_flag[idx] and not np.isnan(pitches[idx]) else 0
        )
        if 50 < pitch_hz < 5000:
            input_midi = 69 + 12 * np.log2(pitch_hz / 440.0)
            diff = abs(input_midi - res_midi)
            if diff <= threshold:
                amp = rms[min(idx, len(rms) - 1)] * (1 - diff / threshold)
                amp_env_frames[idx] = max(amp, 0.1)
    return amp_env_frames


def _process_resonance(
    signal, sample_rate, resonant_freqs, decay, threshold, hop_length
):
    pitches, voiced_flag, _ = librosa.pyin(
        signal, fmin=50, fmax=5000, sr=sample_rate, hop_length=hop_length
    )
    rms = librosa.feature.rms(y=signal, hop_length=hop_length)[0]

    total_samples = len(signal)
    wet_output = np.zeros(total_samples, dtype=np.float64)
    t = np.arange(total_samples) / sample_rate
    num_frames = len(pitches)
    alpha = _calculate_alpha(decay, sample_rate)

    for res_freq in resonant_freqs:
        res_midi = 69 + 12 * np.log2(res_freq / 440.0)
        amp_env_frames = _compute_envelope(
            num_frames, pitches, voiced_flag, rms, res_midi, threshold
        )

        amp_env = np.repeat(amp_env_frames, hop_length)
        amp_env = (
            np.pad(amp_env, (0, total_samples - len(amp_env)))
            if len(amp_env) < total_samples
            else amp_env[:total_samples]
        )

        if alpha > 0:
            amp_env = scipy.signal.lfilter([1.0 - alpha], [1.0, -alpha], amp_env)

        for harmonic in [res_freq * 2**n for n in range(0, 3)]:
            wet_output += np.sin(2 * np.pi * harmonic * t) * amp_env

    return wet_output


def sitar_sympathetic_resonance(
    in_path,
    out_path,
    sample_rate=44100,
    resonant_freqs=None,
    decay=1.0,
    wet_mix=0.5,
    threshold=12.0,
):
    input_signal, sample_rate = read_audio(in_path)
    input_signal = ensure_mono(input_signal)

    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)

    resonant_freqs = _get_resonant_freqs(resonant_freqs)
    decay, wet_mix, threshold = float(decay), float(wet_mix), float(threshold)

    wet_output = _process_resonance(
        signal, sample_rate, resonant_freqs, decay, threshold, 256
    )

    wet_output = normalize_audio(wet_output)

    output = ((1.0 - wet_mix) * signal) + (wet_mix * wet_output)
    output = normalize_audio(output)

    write_audio(out_path, output.reshape(-1, 1), sample_rate)
    return output
