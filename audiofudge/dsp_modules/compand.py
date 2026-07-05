"""DSP module for Compand."""

import numpy as np

from .io import read_audio, write_audio


def _apply_compand(
    data,
    sr,
    ratio=1.0,
    threshold_db=-40.0,
    attack_ms=20.0,
    release_ms=500.0,
    knee=0.0,
    makeup_db=0.0,
    detect="peak",
):
    nsamples, num_chans = data.shape

    attack_sec = attack_ms / 1000.0
    release_sec = release_ms / 1000.0

    comp_attack_mult = 10.0 ** (1.0 / (attack_sec * sr))
    comp_release_mult = 0.1 ** (1.0 / (release_sec * sr))

    comp_linear_threshold = 10.0 ** (threshold_db * 0.05)
    if knee == 0.0:
        comp_soft_low_threshold = comp_linear_threshold
        comp_soft_high_threshold = comp_linear_threshold
    else:
        comp_soft_high_threshold = 10.0 ** ((threshold_db + (knee * 6.0)) * 0.05)
        comp_soft_low_threshold = 10.0 ** (
            ((20.0 * np.log10(comp_soft_high_threshold)) - (knee * 12.0)) * 0.05
        )

    comp_db_soft_low_threshold = 20.0 * np.log10(comp_soft_low_threshold)

    gain_table = np.zeros(8192, dtype=np.float32)
    if ratio <= 1.0:
        for i in range(8192):
            insignal = (i + 1) * 0.0001220703125
            indecibel = 20.0 * np.log10(insignal)
            if insignal <= comp_soft_low_threshold:
                gain_table[i] = 1.0
            elif (
                insignal > comp_soft_low_threshold
                and insignal <= comp_soft_high_threshold
            ):
                gaindecibel = ((threshold_db - indecibel) * (1.0 - ratio)) * (
                    (indecibel - comp_db_soft_low_threshold) / (knee * 12.0)
                )
                gain_table[i] = 10.0 ** (gaindecibel * 0.05)
            else:
                gaindecibel = (threshold_db - indecibel) * (1.0 - ratio)
                gain_table[i] = 10.0 ** (gaindecibel * 0.05)
    else:
        for i in range(8192):
            insignal = (i + 1) / 8192.0
            indecibel = 20.0 * np.log10(insignal)
            if insignal > comp_soft_high_threshold:
                gain_table[i] = 1.0
            elif (
                insignal > comp_soft_low_threshold
                and insignal <= comp_soft_high_threshold
            ):
                gaindecibel = ((indecibel - threshold_db) * (ratio - 1.0)) * (
                    (comp_soft_high_threshold - indecibel) / (knee * 12.0)
                )
                gain_table[i] = 10.0 ** (gaindecibel * 0.05)
            else:
                gaindecibel = (indecibel - threshold_db) * (ratio - 1.0)
                gain_table[i] = 10.0 ** (gaindecibel * 0.05)

    comp_root = np.sqrt(np.arange(65536)) / 256.0
    makeup_gain = 10.0 ** (makeup_db * 0.05)
    out_data = np.zeros((nsamples, num_chans), dtype=np.float32)

    level = np.zeros((nsamples, num_chans), dtype=np.float32)
    if detect == "rms":
        import scipy.signal

        rms_arr_size = 64
        b_rms = np.ones(rms_arr_size) / rms_arr_size
        a_rms = [1.0]
        sq = data * data
        meansquare = scipy.signal.lfilter(b_rms, a_rms, sq, axis=0) * 65535.0
        meansquare = np.clip(meansquare.astype(np.int32), 0, 65535)
        level = comp_root[meansquare]
    else:
        level = np.abs(data).astype(np.float32)

    level = np.clip(level, 1e-5, 1.0)

    comp_release_level = np.zeros(num_chans, dtype=np.float32)
    comp_attack_level = np.zeros(num_chans, dtype=np.float32)

    ch_level_tracked = np.zeros_like(level)

    for ch in range(num_chans):
        ch_l = level[:, ch]
        ch_tracked = ch_level_tracked[:, ch]
        c_rel = 0.0
        c_att = 0.0

        for i in range(nsamples):
            c_rel *= comp_release_mult
            c_att *= comp_attack_mult
            v = ch_l[i]

            if v < c_rel:
                c_att = v = c_rel
            elif v > c_att:
                c_rel = v = c_att
            else:
                c_rel = c_att = v

            ch_tracked[i] = v

        comp_release_level[ch] = c_rel
        comp_attack_level[ch] = c_att

    flevelindex = ch_level_tracked * 8191.0
    levelindex = flevelindex.astype(np.int32)
    gainmix = flevelindex - levelindex

    levelindex = np.clip(levelindex, 0, 8190)
    target_gain = (
        gain_table[levelindex]
        + (gain_table[levelindex + 1] - gain_table[levelindex]) * gainmix
    )

    import scipy.signal

    gain = scipy.signal.lfilter([0.5], [1.0, -0.5], target_gain, axis=0)

    out_data = data * gain * makeup_gain
    return np.clip(out_data, -1.0, 1.0)


def compand(
    in_path,
    out_path,
    ratio=1.0,
    threshold_db=-40.0,
    attack_ms=20.0,
    release_ms=500.0,
    knee=0.0,
    makeup_db=0.0,
    detect="peak",
):
    """
    Time-domain dynamics compander (compressor / expander / gate).
    """
    data, sr = read_audio(in_path)
    out_data = _apply_compand(
        data, sr, ratio, threshold_db, attack_ms, release_ms, knee, makeup_db, detect
    )
    write_audio(out_path, out_data, sr)
