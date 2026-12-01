"""DSP module for Freeverb algorithm."""

import numpy as np
from scipy.signal import lfilter

from .io import read_audio, write_audio

# Base tuning values for 44.1kHz
_COMB_TUNING = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617]
_ALLPASS_TUNING = [556, 441, 341, 225]
_STEREO_SPREAD = 23

_FIXED_GAIN = 0.015
_SCALE_WET = 3.0
_SCALE_DRY = 2.0
_SCALE_DAMP = 0.4
_SCALE_ROOM = 0.28
_OFFSET_ROOM = 0.7


def _scale_delay(tuning, sr):
    return int(np.round(tuning * sr / 44100.0))


def _process_comb(x, delay, feedback, damp1):
    """
    Process signal x through a comb filter with a lowpass in the feedback loop.
    This corresponds exactly to the Freeverb comb filter implementation.
    """
    damp2 = 1.0 - damp1

    # b coefficients: z^-D - damp1 * z^-(D+1)
    b = np.zeros(delay + 2)
    b[delay] = 1.0
    b[delay + 1] = -damp1

    # a coefficients: 1 - damp1 * z^-1 - feedback * damp2 * z^-D
    a = np.zeros(delay + 1)
    a[0] = 1.0
    a[1] = -damp1
    a[delay] = -feedback * damp2

    import typing

    return typing.cast(np.ndarray, lfilter(b, a, x))


def _process_allpass(x, delay, feedback):
    """
    Process signal x through a Schroeder allpass filter.
    This corresponds exactly to the Freeverb allpass filter implementation.
    """
    # b coefficients: -1 + (1 + feedback) * z^-D
    b = np.zeros(delay + 1)
    b[0] = -1.0
    b[delay] = 1.0 + feedback

    # a coefficients: 1 - feedback * z^-D
    a = np.zeros(delay + 1)
    a[0] = 1.0
    a[delay] = -feedback

    import typing

    return typing.cast(np.ndarray, lfilter(b, a, x))


def freeverb(
    in_path,
    out_path,
    roomsize=0.5,
    damp=0.5,
    wet=1.0 / 3.0,
    dry=0.0,
    width=1.0,
):
    data, sr = read_audio(in_path)
    nsamples, num_chans = data.shape

    # Mix input to mono for the reverb tank
    if num_chans > 1:
        mono_in = (data[:, 0] + data[:, 1]) * _FIXED_GAIN
    else:
        mono_in = (data[:, 0] + data[:, 0]) * _FIXED_GAIN

    # Scale parameters
    roomsize1 = (roomsize * _SCALE_ROOM) + _OFFSET_ROOM
    damp1 = damp * _SCALE_DAMP
    wet_scaled = wet * _SCALE_WET
    dry_scaled = dry * _SCALE_DRY

    wet1 = wet_scaled * (width / 2.0 + 0.5)
    wet2 = wet_scaled * ((1.0 - width) / 2.0)

    # Output accumulators
    outL = np.zeros(nsamples, dtype=np.float32)
    outR = np.zeros(nsamples, dtype=np.float32)

    # Process parallel comb filters
    for tuning in _COMB_TUNING:
        delayL = _scale_delay(tuning, sr)
        delayR = _scale_delay(tuning + _STEREO_SPREAD, sr)

        outL += _process_comb(mono_in, delayL, roomsize1, damp1)
        outR += _process_comb(mono_in, delayR, roomsize1, damp1)

    # Process series allpass filters
    for tuning in _ALLPASS_TUNING:
        delayL = _scale_delay(tuning, sr)
        delayR = _scale_delay(tuning + _STEREO_SPREAD, sr)

        outL = _process_allpass(outL, delayL, 0.5)
        outR = _process_allpass(outR, delayR, 0.5)

    # Mix down
    inL = data[:, 0]
    inR = data[:, 1] if num_chans > 1 else data[:, 0]

    finalL = outL * wet1 + outR * wet2 + inL * dry_scaled
    finalR = outR * wet1 + outL * wet2 + inR * dry_scaled

    if num_chans == 1:
        out_data = ((finalL + finalR) / 2.0).reshape(-1, 1)
    else:
        out_data = np.column_stack((finalL, finalR))

    write_audio(out_path, np.clip(out_data, -1.0, 1.0), sr)
