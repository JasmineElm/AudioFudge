"""DSP module for Glitch."""

import numpy as np
from scipy.signal import istft, resample, stft

from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _retrigger(segment, divisions=4):
    chunk = segment[: len(segment) // divisions]
    return np.tile(chunk, divisions)[: len(segment)]


def _pitch_shift(segment, n_steps=4):
    factor = 2 ** (n_steps / 12)
    shifted = resample(segment, int(len(segment) / factor))
    return resample(shifted, len(segment))


def _reverse(segment):
    return segment[::-1]


def _quantize(segment, bits=8):
    levels = 2**bits
    return np.round(segment * (levels - 1)) / (levels - 1)


def _sample_rate_reduce(segment, sr, factor=4):
    low_sr = sr // factor
    reduced = resample(segment, int(len(segment) * low_sr / sr))
    return resample(reduced, len(segment))


def _comb_delay(segment, sr, delay_ms=10, feedback=0.5):
    delay_samples = int(sr * delay_ms / 1000)
    output = segment.copy()
    for i in range(delay_samples, len(segment)):
        output[i] += feedback * output[i - delay_samples]
    return np.clip(output, -1.0, 1.0)


def _time_stretch(segment, sr, rate=2.0):
    n_fft = 512
    hop_length = n_fft // 4
    _, _, spec = stft(segment, fs=sr, nperseg=n_fft, noverlap=n_fft - hop_length)

    new_length = max(2, int(spec.shape[1] / rate))
    time_old = np.arange(spec.shape[1])
    time_new = np.linspace(0, spec.shape[1] - 1, new_length)

    mag, phase = np.abs(spec), np.angle(spec)
    new_mag = np.zeros((mag.shape[0], new_length), dtype=mag.dtype)
    new_phase = np.zeros((phase.shape[0], new_length), dtype=phase.dtype)

    for i in range(mag.shape[0]):
        new_mag[i] = np.interp(time_new, time_old, mag[i])
        new_phase[i] = np.interp(time_new, time_old, np.unwrap(phase[i]))

    new_spec = new_mag * np.exp(1j * new_phase)
    _, stretched = istft(new_spec, fs=sr, nperseg=n_fft, noverlap=n_fft - hop_length)

    if len(stretched) > len(segment):
        return stretched[: len(segment)]
    return np.pad(stretched, (0, len(segment) - len(stretched)), "constant")


def _ring_mod(segment, sr, freq=100):
    t = np.arange(len(segment)) / sr
    modulator = np.sin(2 * np.pi * freq * t)
    return segment * modulator


def _granular_chop(segment, sr, grain_size=0.02):
    grain_samples = int(sr * grain_size)
    grains = [
        segment[i : i + grain_samples] for i in range(0, len(segment), grain_samples)
    ]
    np.random.shuffle(grains)

    output = np.concatenate([g[:grain_samples] for g in grains if len(g) > 0])[
        : len(segment)
    ]
    if len(output) < len(segment):
        output = np.pad(output, (0, len(segment) - len(output)), "constant")
    return output


def _bit_flip(segment, flip_prob=0.05):
    mask = np.random.random(len(segment)) < flip_prob
    return np.where(mask, -segment, segment)


def _spectral_freeze(segment, sr):
    n_fft = 512
    hop_length = 256
    _, _, spec = stft(segment, fs=sr, nperseg=n_fft, noverlap=n_fft - hop_length)

    if spec.shape[1] > 0:
        freeze_frame = np.random.randint(spec.shape[1])
        frozen_spec = np.tile(spec[:, [freeze_frame]], (1, spec.shape[1]))
        _, output = istft(
            frozen_spec, fs=sr, nperseg=n_fft, noverlap=n_fft - hop_length
        )

        if len(output) > len(segment):
            return output[: len(segment)]
        return np.pad(output, (0, len(segment) - len(output)), "constant")
    return segment


def _glitch_core(
    input_signal, sample_rate=44100, n_segments=32, intensity=0.5, loop_length=2.0
):
    n_segments, intensity, loop_length = (
        int(float(n_segments)),
        float(intensity),
        float(loop_length),
    )
    audio = np.array(input_signal, dtype=np.float64)
    audio = ensure_mono(audio)

    audio = normalize_audio(audio)

    loop_samples = int(loop_length * sample_rate)
    if len(audio) > loop_samples:
        audio = audio[:loop_samples]
    elif len(audio) < loop_samples:
        audio = np.tile(audio, (loop_samples // len(audio) + 1))[:loop_samples]

    segment_length = loop_samples // n_segments
    segments = [
        audio[i : i + segment_length] for i in range(0, loop_samples, segment_length)
    ]
    if len(segments[-1]) < segment_length:
        segments[-1] = np.pad(
            segments[-1], (0, segment_length - len(segments[-1])), "constant"
        )

    n_glitch = int(n_segments * intensity)
    glitch_indices = np.random.choice(n_segments, n_glitch, replace=False)

    effects = [
        ("retrigger", lambda x: _retrigger(x, divisions=4)),
        ("pitch_shift", lambda x: _pitch_shift(x, n_steps=4)),
        ("reverse", _reverse),
        ("quantize", lambda x: _quantize(x, bits=6)),
        ("sample_rate_reduce", lambda x: _sample_rate_reduce(x, sample_rate, factor=4)),
        (
            "comb_delay",
            lambda x: _comb_delay(x, sample_rate, delay_ms=10, feedback=0.5),
        ),
        ("time_stretch", lambda x: _time_stretch(x, sample_rate, rate=2.0)),
        ("ring_mod", lambda x: _ring_mod(x, sample_rate, freq=100)),
        ("granular_chop", lambda x: _granular_chop(x, sample_rate, grain_size=0.02)),
        ("bit_flip", lambda x: _bit_flip(x, flip_prob=0.05)),
        ("spectral_freeze", lambda x: _spectral_freeze(x, sample_rate)),
    ]

    for idx in glitch_indices:
        _, effect_func = effects[np.random.randint(len(effects))]
        segments[idx] = effect_func(segments[idx])

    return np.concatenate(segments)


def glitch_machine(in_path, out_path, n_segments=32, intensity=0.5, loop_length=2.0):
    audio, sr = read_audio(in_path)
    audio = ensure_mono(audio)

    output_audio = _glitch_core(audio, sr, n_segments, intensity, loop_length)
    write_audio(out_path, output_audio.reshape(-1, 1), sr)


def glitch(
    in_path, out_path, sample_rate=44100, n_segments=32, intensity=0.5, loop_length=2.0
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    processed = _glitch_core(
        data, sr, n_segments=n_segments, intensity=intensity, loop_length=loop_length
    )
    write_audio(out_path, processed.reshape(-1, 1), sr)
