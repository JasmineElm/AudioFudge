"""DSP module for Moog Ladder."""

import math

import numpy as np

from .envelopes import parse_envelope
from .io import read_audio, write_audio
from .utils import normalize_audio


# -----------------------------------------------------------------------------
# Moog Ladder Filter
# Implements five circuit models of the classic 4-pole 24 dB/oct resonant LPF.
#
# Model credits and licences (see Sources/filter/MoogLadders/):
#   krajeski     - Aaron Krajeski, Unlicense / public domain
#   stilson      - Tim Stilson / David Lowenfels (moog~), Unlicense / public domain
#   musicdsp     - Anonymous, musicdsp.org; suggested CC-BY-SA
#   improved     - Stefano D'Angelo & Vesa Välimäki, ISC licence
#   huovilainen  - Antti Huovilainen / Victor Lazzarini (CSound5), LGPLv2.1
#
# All five are translated from the C++11 reference implementations collected by
# ddiakopoulos at https://github.com/ddiakopoulos/MoogLadders (Unlicense).
# -----------------------------------------------------------------------------

_STILSON_GT = [
    0.999969,
    0.990082,
    0.980347,
    0.970764,
    0.961304,
    0.951996,
    0.94281,
    0.933777,
    0.924866,
    0.916077,
    0.90741,
    0.898865,
    0.890442,
    0.882141,
    0.873962,
    0.865906,
    0.857941,
    0.850067,
    0.842346,
    0.834686,
    0.827148,
    0.819733,
    0.812378,
    0.805145,
    0.798004,
    0.790955,
    0.783997,
    0.77713,
    0.770355,
    0.763672,
    0.75708,
    0.75058,
    0.744141,
    0.737793,
    0.731537,
    0.725342,
    0.719238,
    0.713196,
    0.707245,
    0.701355,
    0.695557,
    0.689819,
    0.684174,
    0.678558,
    0.673035,
    0.667572,
    0.66217,
    0.65686,
    0.651581,
    0.646393,
    0.641235,
    0.636169,
    0.631134,
    0.62619,
    0.621277,
    0.616425,
    0.611633,
    0.606903,
    0.602234,
    0.597626,
    0.593048,
    0.588531,
    0.584045,
    0.579651,
    0.575287,
    0.570953,
    0.566681,
    0.562469,
    0.558289,
    0.554169,
    0.550079,
    0.546051,
    0.542053,
    0.538116,
    0.53421,
    0.530334,
    0.52652,
    0.522736,
    0.518982,
    0.515289,
    0.511627,
    0.507996,
    0.504425,
    0.500885,
    0.497375,
    0.493896,
    0.490448,
    0.487061,
    0.483704,
    0.480377,
    0.477081,
    0.473816,
    0.470581,
    0.467377,
    0.464203,
    0.46109,
    0.457977,
    0.454926,
    0.451874,
    0.448883,
    0.445892,
    0.442932,
    0.440033,
    0.437134,
    0.434265,
    0.431427,
    0.428619,
    0.425842,
    0.423096,
    0.42038,
    0.417664,
    0.415009,
    0.412354,
    0.409729,
    0.407135,
    0.404572,
    0.402008,
    0.399506,
    0.397003,
    0.394501,
    0.392059,
    0.389618,
    0.387207,
    0.384827,
    0.382477,
    0.380127,
    0.377808,
    0.375488,
    0.37323,
    0.370972,
    0.368713,
    0.366516,
    0.364319,
    0.362122,
    0.359985,
    0.357849,
    0.355713,
    0.353607,
    0.351532,
    0.349457,
    0.347412,
    0.345398,
    0.343384,
    0.34137,
    0.339417,
    0.337463,
    0.33551,
    0.333588,
    0.331665,
    0.329773,
    0.327911,
    0.32605,
    0.324188,
    0.322357,
    0.320557,
    0.318756,
    0.316986,
    0.315216,
    0.313446,
    0.311707,
    0.309998,
    0.308289,
    0.30658,
    0.304901,
    0.303223,
    0.301575,
    0.299927,
    0.298309,
    0.296692,
    0.295074,
    0.293488,
    0.291931,
    0.290375,
    0.288818,
    0.287262,
    0.285736,
    0.284241,
    0.282715,
    0.28125,
    0.279755,
    0.27829,
    0.276825,
    0.275391,
    0.273956,
    0.272552,
    0.271118,
    0.269745,
    0.268341,
    0.266968,
    0.265594,
    0.264252,
    0.262909,
    0.261566,
    0.260223,
    0.258911,
    0.257599,
    0.256317,
    0.255035,
    0.25375,
]


def _stilson_gain_table():
    return _STILSON_GT


def moog_ladder(
    in_path,
    out_path,
    cutoff=1000.0,
    resonance=0.1,
    model="krajeski",
    drive=1.0,
    normalize=False,
):
    """
    4-pole Moog ladder lowpass filter with selectable circuit model.

    cutoff    - cutoff frequency in Hz (envelope supported).
    resonance - feedback/resonance 0..1 (envelope supported; values >= 1 may
                self-oscillate on the huovilainen and improved models).
    drive     - input gain multiplier. Controls nonlinearity saturation depth.
    model     - filter topology:
                  krajeski    Krajeski tanh correction of Stilson/Smith (Unlicense)
                  huovilainen Physically-modelled transistors + 2x oversampling (LGPLv2.1)
                  stilson     Stilson/Smith IIR cascade with gain table (Unlicense)
                  musicdsp    Bilinear one-pole cascade, musicdsp.org (CC-BY-SA suggested)
                  improved    D'Angelo & Valimaki circuit analysis (ISC)
    normalize - peak-normalise output to 0 dB.
    """
    data, sr = read_audio(in_path)
    nsamples, nchans = data.shape

    cutoff_env = np.clip(
        parse_envelope(cutoff, nsamples, default_val=1000.0), 20.0, sr * 0.49
    )
    res_env = np.clip(parse_envelope(resonance, nsamples, default_val=0.1), 0.0, 1.5)
    drive_scalar = float(drive) if not isinstance(drive, (tuple, str)) else 1.0

    out_data = np.zeros((nsamples, nchans), dtype=np.float64)

    for ch in range(nchans):
        ch_in = data[:, ch].astype(np.float64)
        ch_out = np.zeros(nsamples, dtype=np.float64)

        if model == "krajeski":
            state = [0.0] * 5
            dly = [0.0] * 5
            g_comp = 1.0
            for n in range(nsamples):
                wc = 2.0 * math.pi * cutoff_env[n] / sr
                wc2 = wc * wc
                wc3 = wc2 * wc
                wc4 = wc2 * wc2
                g = 0.9892 * wc - 0.4342 * wc2 + 0.1381 * wc3 - 0.0202 * wc4
                g_res = res_env[n] * (1.0029 + 0.0526 * wc - 0.926 * wc2 + 0.0218 * wc3)
                x = ch_in[n] * drive_scalar
                state[0] = math.tanh(g * (x - 4.0 * g_res * (state[4] - g_comp * x)))
                for i in range(4):
                    val = (
                        g * (0.3 / 1.3 * state[i] + 1.0 / 1.3 * dly[i] - state[i + 1])
                        + state[i + 1]
                    )
                    state[i + 1] = max(-1e30, min(1e30, val))
                    dly[i] = state[i]
                ch_out[n] = state[4]

        elif model == "huovilainen":
            thermal = 0.000025
            stage = [0.0] * 4
            dly = [0.0] * 6
            stage_tanh = [0.0] * 3
            for n in range(nsamples):
                fc = cutoff_env[n] / sr
                f = fc * 0.5
                fc2 = fc * fc
                fc3 = fc2 * fc
                fcr = 1.8730 * fc3 + 0.4955 * fc2 - 0.6490 * fc + 0.9988
                acr = -3.9364 * fc2 + 1.8409 * fc + 0.9968
                tune = (1.0 - math.exp(-2.0 * math.pi * f * fcr)) / thermal
                resq = 4.0 * min(1.0, res_env[n]) * acr
                x = ch_in[n] * drive_scalar
                for _j in range(2):
                    inp = x - resq * dly[5]
                    new0 = dly[0] + tune * (math.tanh(inp * thermal) - stage_tanh[0])
                    dly[0] = stage[0] = new0
                    for k in range(1, 4):
                        stage_tanh[k - 1] = math.tanh(stage[k - 1] * thermal)
                        if k != 3:
                            stage[k] = dly[k] + tune * (
                                stage_tanh[k - 1] - stage_tanh[k]
                            )
                        else:
                            stage[k] = dly[k] + tune * (
                                stage_tanh[k - 1] - math.tanh(dly[k] * thermal)
                            )
                        dly[k] = stage[k]
                    dly[5] = (stage[3] + dly[4]) * 0.5
                    dly[4] = stage[3]
                ch_out[n] = dly[5]

        elif model == "stilson":
            table = _stilson_gain_table()

            def _msat(v):
                return 0.5 * (abs(v + 0.95) - abs(v - 0.95))

            state = [0.0] * 4
            output = 0.0
            for n in range(nsamples):
                fc = cutoff_env[n] / sr
                fc2 = fc * fc
                fc3 = fc2 * fc
                p = -0.69346 * fc3 - 0.59515 * fc2 + 3.2937 * fc - 1.0072
                p = max(0.0, min(1.0, p))
                ix = p * 99.0
                ixint = int(math.floor(ix))
                ixfrac = ix - ixint
                gi_lo = min(ixint + 99, 198)
                gi_hi = min(ixint + 100, 198)
                q = min(1.0, res_env[n]) * (
                    table[gi_lo] * (1.0 - ixfrac) + table[gi_hi] * ixfrac
                )
                inp = ch_in[n] * drive_scalar * 0.65
                output = 0.25 * (inp - output)
                for pole in range(4):
                    local = state[pole]
                    output = _msat(output + p * (output - local))
                    state[pole] = output
                    output = _msat(output + local)
                if -1e-8 < output < 1e-8:
                    output = 0.0
                ch_out[n] = output
                output *= q

        elif model == "musicdsp":
            stage = [0.0] * 4
            dly = [0.0] * 4
            for n in range(nsamples):
                c = 2.0 * cutoff_env[n] / sr
                p_v = c * (1.8 - 0.8 * c)
                k_v = 2.0 * math.sin(c * math.pi * 0.5) - 1.0
                t1 = (1.0 - p_v) * 1.386249
                t2 = 12.0 + t1 * t1
                denom = t2 - 6.0 * t1
                if abs(denom) < 1e-12:
                    denom = 1e-12
                res_s = res_env[n] * (t2 + 6.0 * t1) / denom
                x = ch_in[n] * drive_scalar - res_s * stage[3]
                stage[0] = x * p_v + dly[0] * p_v - k_v * stage[0]
                stage[1] = stage[0] * p_v + dly[1] * p_v - k_v * stage[1]
                stage[2] = stage[1] * p_v + dly[2] * p_v - k_v * stage[2]
                stage[3] = stage[2] * p_v + dly[3] * p_v - k_v * stage[3]
                stage[3] -= (stage[3] ** 3) / 6.0
                dly[0] = x
                dly[1] = stage[0]
                dly[2] = stage[1]
                dly[3] = stage[2]
                ch_out[n] = stage[3]

        elif model == "improved":
            vt = 0.312
            v = [0.0] * 4
            dv = [0.0] * 4
            tv = [0.0] * 4
            for n in range(nsamples):
                fc_v = cutoff_env[n]
                res_v = res_env[n]
                xc = math.pi * fc_v / sr
                g = 4.0 * math.pi * vt * fc_v * (1.0 - xc) / (1.0 + xc)
                inp = ch_in[n] * drive_scalar
                dv0 = -g * (math.tanh((inp + res_v * v[3]) / (2.0 * vt)) + tv[0])
                v[0] += (dv0 + dv[0]) / (2.0 * sr)
                dv[0] = dv0
                tv[0] = math.tanh(v[0] / (2.0 * vt))
                dv1 = g * (tv[0] - tv[1])
                v[1] += (dv1 + dv[1]) / (2.0 * sr)
                dv[1] = dv1
                tv[1] = math.tanh(v[1] / (2.0 * vt))
                dv2 = g * (tv[1] - tv[2])
                v[2] += (dv2 + dv[2]) / (2.0 * sr)
                dv[2] = dv2
                tv[2] = math.tanh(v[2] / (2.0 * vt))
                dv3 = g * (tv[2] - tv[3])
                v[3] += (dv3 + dv[3]) / (2.0 * sr)
                dv[3] = dv3
                tv[3] = math.tanh(v[3] / (2.0 * vt))
                ch_out[n] = v[3]

        else:
            raise ValueError(
                f"Unknown moog_ladder model '{model}'. "
                "Choose from: krajeski, huovilainen, stilson, musicdsp, improved."
            )

        out_data[:, ch] = ch_out

    out_data = out_data.astype(np.float32)
    if normalize:
        out_data = normalize_audio(out_data)

    write_audio(out_path, out_data, sr)
