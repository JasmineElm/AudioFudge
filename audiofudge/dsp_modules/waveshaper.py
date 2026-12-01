"""DSP module for Waveshaper."""

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio


def waveshaper(
    in_path,
    out_path,
    mode="arctan",
    drive=1.0,
    mix=1.0,
    makeup_db=0.0,
):
    """
    Waveshaping distortion based on Hayes Distortion clipping functions.

    Modes:
      - arctan: atan soft clipping
      - exp: asymmetric exponential soft clipping
      - tanh: tanh soft clipping
      - cubic: cubic soft clipping
      - hard: hard clipping
      - fastatan: fast approximation of atan soft clipping
      - foldback: wavefolder that mirrors peaks back inward
      - softclip: piecewise smooth symmetric soft clipper
      - rational: rational curve (abs based)
      - sine: sine wave overdrive
      - kclip: fractional amount clipping
      - gloubi: Gloubi-boulga exponential distortion

    drive accepts envelope values (float, shape:value string, or tuple).
    mix accepts envelope values in 0..1 and crossfades dry/wet.
    """
    data, sr = read_audio(in_path)
    nsamples, _nchans = data.shape

    drive_env = parse_envelope(drive, nsamples, default_val=1.0).astype(np.float32)
    # Keep drive positive and bounded for numerical stability.
    drive_env = np.clip(drive_env, 0.01, 64.0)

    mix_env = parse_envelope(mix, nsamples, default_val=1.0).astype(np.float32)
    mix_env = np.clip(mix_env, 0.0, 1.0)

    x = data.astype(np.float32)
    driven = x * drive_env[:, np.newaxis]

    mode_l = str(mode).strip().lower()
    if mode_l == "arctan":
        wet = np.arctan(driven) * 0.5
    elif mode_l == "exp":
        wet = np.where(
            driven > 0.0,
            1.0 - np.exp(-driven),
            -1.0 + np.exp(driven),
        )
    elif mode_l == "tanh":
        wet = np.tanh(driven)
    elif mode_l == "cubic":
        clipped = np.clip(driven, -1.0, 1.0)
        wet = (clipped - (clipped**3) / 3.0) * 1.5
    elif mode_l == "hard":
        wet = np.clip(driven, -1.0, 1.0)
    elif mode_l == "fastatan":
        wet = driven / (1.0 + 0.28 * (driven**2))
    elif mode_l == "foldback":
        threshold = 1.0
        folded = (
            np.abs(np.abs(np.fmod(driven - threshold, threshold * 4)) - threshold * 2)
            - threshold
        )
        wet = np.where(np.abs(driven) > threshold, folded, driven)
    elif mode_l == "softclip":
        a = 0.5
        v = np.abs(driven)
        cond1 = v < a
        cond2 = (v >= a) & (v <= 1.0)
        curve = a + (v - a) / (1.0 + ((v - a) / (1.0 - a)) ** 2)
        wet_abs = np.where(cond1, v, np.where(cond2, curve, (a + 1.0) / 2.0))
        wet = wet_abs * np.sign(driven)
    elif mode_l == "rational":
        a = 0.5
        wet = (
            driven
            * (np.abs(driven) + a)
            / (driven**2 + (a - 1.0) * np.abs(driven) + 1.0)
        )
    elif mode_l == "sine":
        a = 0.8
        z = np.pi * a
        s = 1.0 / np.sin(z)
        b = 1.0 / a
        wet = np.where(
            driven > b, 1.0, np.where(driven < -b, -1.0, np.sin(z * driven) * s)
        )
    elif mode_l == "kclip":
        amount = 0.8
        k = 2.0 * amount / (1.0 - amount)
        wet = (1.0 + k) * driven / (1.0 + k * np.abs(driven))
    elif mode_l == "gloubi":
        x_val = np.clip(driven * 0.686306, -20.0, 20.0)
        a = 1.0 + np.exp(np.sqrt(np.abs(x_val)) * -0.75)
        wet = (np.exp(x_val) - np.exp(-x_val * a)) / (np.exp(x_val) + np.exp(-x_val))
    else:
        raise ValueError(
            f"Unknown waveshaper mode '{mode}'. Choose: arctan, exp, tanh, cubic, hard, fastatan, foldback, softclip, rational, sine, kclip, gloubi"
        )

    out = x * (1.0 - mix_env[:, np.newaxis]) + wet * mix_env[:, np.newaxis]
    makeup = 10.0 ** (float(makeup_db) * 0.05)
    out *= makeup

    out = np.clip(out, -1.0, 1.0)
    write_audio(out_path, out, sr)
