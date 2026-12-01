"""DSP module for Sox Utils."""

from pathlib import Path

import numpy as np
import scipy.signal


def _apply_biquad_block_rate(data, sr, get_coefs_fn, param_env):
    """
    Helper to apply a time-varying biquad filter block-by-block.
    """

    nsamples, nchans = data.shape
    block_size = 128
    out_data = np.zeros_like(data)
    z = np.zeros((2, nchans))

    for start in range(0, nsamples, block_size):
        end = min(nsamples, start + block_size)
        p_val = param_env[start]
        b, a = get_coefs_fn(p_val, sr)

        # Check coefficients stability
        if np.any(np.isnan(b)) or np.any(np.isnan(a)) or a[0] == 0:
            b, a = [1.0, 0.0, 0.0], [1.0, 0.0, 0.0]

        for ch in range(nchans):
            filtered, z[:, ch] = scipy.signal.lfilter(
                b, a, data[start:end, ch], zi=z[:, ch]
            )
            out_data[start:end, ch] = filtered

    return out_data


def _make_firfit_filter(knots_param, num_taps, rate):
    knots = []
    if isinstance(knots_param, str):
        knots_path = Path(knots_param)
        if knots_path.exists():
            with knots_path.open() as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    if len(parts) >= 2:
                        knots.append((float(parts[0]), float(parts[1])))
        else:
            for pair in knots_param.split(","):
                if not pair.strip():
                    continue
                parts = pair.split(":")
                if len(parts) == 2:
                    knots.append((float(parts[0]), float(parts[1])))
    elif isinstance(knots_param, list):
        knots = knots_param

    if not knots:
        return np.array([1.0] + [0.0] * (num_taps - 1), dtype=np.float32)

    knots = sorted(knots, key=lambda k: k[0])
    num_knots = len(knots)
    fs = np.zeros(num_knots)
    gains = np.zeros(num_knots)
    for i, (freq, gain) in enumerate(knots):
        fs[i] = np.log(max(freq, 1.0))
        gains[i] = gain

    from scipy.interpolate import CubicSpline

    if num_knots >= 3:
        cs = CubicSpline(fs, gains, bc_type="natural")
    else:
        from scipy.interpolate import interp1d

        cs = interp1d(fs, gains, fill_value="extrapolate", kind="linear")

    work_len = 8192
    while work_len < rate / 2:
        work_len <<= 1

    work_freqs = np.linspace(0, rate / 2.0, work_len // 2 + 1)
    gain_db = np.zeros(work_len // 2 + 1)
    for i, f in enumerate(work_freqs):
        f_log = np.log(max(f, 1.0))
        if f_log < fs[0]:
            gain_db[i] = gains[0]
        elif f_log > fs[-1]:
            gain_db[i] = gains[-1]
        else:
            gain_db[i] = cs(f_log)

    gain_linear = 10.0 ** (gain_db * 0.05)
    full_gain = np.zeros(work_len, dtype=np.float32)
    full_gain[: work_len // 2 + 1] = gain_linear
    full_gain[work_len // 2 + 1 :] = gain_linear[1 : work_len // 2][::-1]

    h = np.fft.ifft(full_gain).real
    h = np.fft.fftshift(h)

    start_idx = (work_len - num_taps) // 2
    h = h[start_idx : start_idx + num_taps]

    N = num_taps
    n_arr = np.arange(N)
    win = (
        0.3635819
        - 0.4891775 * np.cos(2.0 * np.pi * n_arr / (N - 1))
        + 0.1365995 * np.cos(4.0 * np.pi * n_arr / (N - 1))
        - 0.0106411 * np.cos(6.0 * np.pi * n_arr / (N - 1))
    )
    h *= win

    return h.astype(np.float32)


def _make_loudness_filter(n, start, delta, rate):
    iso226_table = [
        (20, 0.532, -31.6, 78.5),
        (25, 0.506, -27.2, 68.7),
        (31.5, 0.480, -23.0, 59.5),
        (40, 0.455, -19.1, 51.1),
        (50, 0.432, -15.9, 44.0),
        (63, 0.409, -13.0, 37.5),
        (80, 0.387, -10.3, 31.5),
        (100, 0.367, -8.1, 26.5),
        (125, 0.349, -6.2, 22.1),
        (160, 0.330, -4.5, 17.9),
        (200, 0.315, -3.1, 14.4),
        (250, 0.301, -2.0, 11.4),
        (315, 0.288, -1.1, 8.6),
        (400, 0.276, -0.4, 6.2),
        (500, 0.267, 0.0, 4.4),
        (630, 0.259, 0.3, 3.0),
        (800, 0.253, 0.5, 2.2),
        (1000, 0.250, 0.0, 2.4),
        (1250, 0.246, -2.7, 3.5),
        (1600, 0.244, -4.1, 1.7),
        (2000, 0.243, -1.0, -1.3),
        (2500, 0.243, 1.7, -4.2),
        (3150, 0.243, 2.5, -6.0),
        (4000, 0.242, 1.2, -5.4),
        (5000, 0.242, -2.1, -1.5),
        (6300, 0.245, -7.1, 6.0),
        (8000, 0.254, -11.2, 12.6),
        (10000, 0.271, -10.7, 13.9),
        (12500, 0.301, -3.1, 12.3),
    ]

    def get_spl(phon, f, af, lu, tf):
        term1 = 4.47e-3 * (10.0 ** (0.025 * phon) - 1.15)
        term2 = (0.4 * 10.0 ** ((tf + lu) / 10.0 - 9.0)) ** af
        arg = max(1e-20, term1 + term2)
        return (10.0 / af) * np.log10(arg) - lu + 94.0

    length = len(iso226_table) + 2
    fs = np.zeros(length)
    spl = np.zeros(length)

    fs[0] = np.log(1.0)
    spl[0] = delta * 0.2
    for i in range(len(iso226_table)):
        f, af, lu, tf = iso226_table[i]
        spl[i + 1] = get_spl(start + delta, f, af, lu, tf) - get_spl(
            start, f, af, lu, tf
        )
        fs[i + 1] = np.log(f)

    fs[-1] = np.log(100000.0)
    spl[-1] = spl[0]

    from scipy.interpolate import CubicSpline

    cs = CubicSpline(fs, spl, bc_type="natural")

    work_len = 8192
    while work_len < rate / 2:
        work_len <<= 1

    work_freqs = np.linspace(0, rate / 2.0, work_len // 2 + 1)
    gain_db = np.zeros(work_len // 2 + 1)
    for i, f in enumerate(work_freqs):
        if f < 1.0:
            gain_db[i] = spl[0]
        else:
            gain_db[i] = cs(np.log(f))

    gain_linear = 10.0 ** (gain_db * 0.05)

    full_gain = np.zeros(work_len, dtype=np.float32)
    full_gain[: work_len // 2 + 1] = gain_linear
    full_gain[work_len // 2 + 1 :] = gain_linear[1 : work_len // 2][::-1]

    h = np.fft.ifft(full_gain).real
    h = np.fft.fftshift(h)

    start_idx = (work_len - n) // 2
    h = h[start_idx : start_idx + n]

    A = 40.0 + (2.0 / 3.0) * abs(delta)
    if A > 50.0:
        beta = 0.1102 * (A - 8.7)
    elif A > 21.0:
        beta = 0.5842 * ((A - 21.0) ** 0.4) + 0.07886 * (A - 21.0)
    else:
        beta = 0.0

    win = np.kaiser(n, beta)
    h *= win

    return h.astype(np.float32)


def _apply_earwax(data):
    filt = [
        4,
        -6,
        4,
        -11,
        -1,
        -5,
        3,
        3,
        -2,
        5,
        -5,
        0,
        9,
        1,
        6,
        3,
        -4,
        -1,
        -5,
        -3,
        -2,
        -5,
        -7,
        1,
        6,
        -7,
        30,
        -29,
        12,
        -3,
        -11,
        4,
        -3,
        7,
        -20,
        23,
        2,
        0,
        1,
        -6,
        -14,
        -5,
        15,
        -18,
        6,
        7,
        15,
        -10,
        -14,
        22,
        -7,
        -2,
        -4,
        9,
        6,
        -12,
        6,
        -6,
        0,
        -11,
        0,
        -5,
        4,
        0,
    ]
    h30 = np.array([filt[2 * i] for i in range(32)]) / 64.0
    h330 = np.array([filt[2 * i + 1] for i in range(32)]) / 64.0

    x_L = data[:, 0]
    x_R = data[:, 1]

    y_L = scipy.signal.lfilter(h30, 1, x_L) + scipy.signal.lfilter(h330, 1, x_R)
    y_R = scipy.signal.lfilter(h30, 1, x_R) + scipy.signal.lfilter(h330, 1, x_L)

    gain_correction = 10.0 ** (-4.4 * 0.05)
    out_data = np.stack([y_L, y_R], axis=1) * gain_correction
    return np.clip(out_data, -1.0, 1.0)


def detect_vad_segments(
    data, sr, threshold_db=-35.0, trigger_ms=250.0, gap_ms=250.0, pre_trigger_ms=100.0
):
    nsamples = len(data)
    frame_size = int(0.02 * sr)
    if frame_size <= 0:
        return [(0, nsamples)]

    rms_threshold = 10.0 ** (threshold_db * 0.05)

    sq = np.mean(data**2, axis=1)
    window_len = frame_size
    box = np.ones(window_len) / window_len
    sq_padded = np.pad(sq, window_len // 2, mode="reflect")
    smooth_energy = np.convolve(sq_padded, box, mode="valid")
    rms = np.sqrt(np.clip(smooth_energy, 1e-10, None))

    is_speech = rms > rms_threshold

    trigger_samples = int((trigger_ms / 1000.0) * sr)
    gap_samples = int((gap_ms / 1000.0) * sr)
    pre_samples = int((pre_trigger_ms / 1000.0) * sr)

    segments = []
    in_speech = False
    speech_start = 0
    silence_counter = 0
    active_counter = 0

    for i in range(nsamples):
        if is_speech[i]:
            silence_counter = 0
            if not in_speech:
                active_counter += 1
                if active_counter >= trigger_samples:
                    in_speech = True
                    speech_start = max(0, i - active_counter - pre_samples)
            else:
                pass
        else:
            active_counter = 0
            if in_speech:
                silence_counter += 1
                if silence_counter >= gap_samples:
                    in_speech = False
                    speech_end = min(nsamples, i - silence_counter + pre_samples)
                    segments.append((speech_start, speech_end))
            else:
                pass

    if in_speech:
        segments.append((speech_start, nsamples))

    return segments
