import importlib

import numpy as np

amplitude_mod = importlib.import_module("audiofudge.dsp_modules.amplitude")
mono2stereo_mod = importlib.import_module("audiofudge.dsp_modules.mono2stereo")
reverse_mod = importlib.import_module("audiofudge.dsp_modules.reverse")
stereo2mono_mod = importlib.import_module("audiofudge.dsp_modules.stereo2mono")


def test_reverse_reverses_samples_and_preserves_sample_rate(monkeypatch):
    in_data = np.array([[1.0], [2.0], [3.0], [4.0]], dtype=np.float32)
    written = {}

    monkeypatch.setattr(reverse_mod, "read_audio", lambda _p: (in_data, 32000))

    def fake_write(out_path, data, sr):
        written["out_path"] = out_path
        written["data"] = data
        written["sr"] = sr

    monkeypatch.setattr(reverse_mod, "write_audio", fake_write)

    reverse_mod.reverse("in.wav", "out.wav")

    np.testing.assert_array_equal(written["data"], in_data[::-1, :])
    assert written["sr"] == 32000


def test_mono2stereo_synthesizes_stereo_channels(monkeypatch):
    t = np.linspace(0.0, 0.1, 4096, endpoint=False, dtype=np.float32)
    mono = (0.5 * np.sin(2.0 * np.pi * 440.0 * t))[:, np.newaxis]
    written = {}

    monkeypatch.setattr(mono2stereo_mod, "read_audio", lambda _p: (mono, 44100))

    def fake_write(_out_path, data, sr):
        written["data"] = data
        written["sr"] = sr

    monkeypatch.setattr(mono2stereo_mod, "write_audio", fake_write)

    mono2stereo_mod.mono2stereo("in.wav", "out.wav")

    assert written["data"].shape == (len(mono), 2)
    assert np.all(np.isfinite(written["data"]))
    assert np.max(np.abs(written["data"])) <= 1.0
    assert written["sr"] == 44100


def test_stereo2mono_l_plus_r_averages_channels(monkeypatch):
    stereo = np.array([[1.0, 3.0], [2.0, 4.0], [-1.0, 1.0]], dtype=np.float32)
    written = {}

    monkeypatch.setattr(stereo2mono_mod, "read_audio", lambda _p: (stereo, 48000))

    def fake_write(_out_path, data, sr):
        written["data"] = data
        written["sr"] = sr

    monkeypatch.setattr(stereo2mono_mod, "write_audio", fake_write)

    stereo2mono_mod.stereo2mono("in.wav", "out.wav", mode="L+R")

    expected = 0.5 * (stereo[:, 0] + stereo[:, 1])
    assert written["data"].shape == (3, 1)
    np.testing.assert_allclose(written["data"][:, 0], expected)
    assert written["sr"] == 48000


def test_stereo2mono_mode_l_selects_left_channel(monkeypatch):
    stereo = np.array([[1.0, 3.0], [2.0, 4.0], [-1.0, 1.0]], dtype=np.float32)
    written = {}

    monkeypatch.setattr(stereo2mono_mod, "read_audio", lambda _p: (stereo, 48000))
    monkeypatch.setattr(
        stereo2mono_mod,
        "write_audio",
        lambda _out_path, data, sr: written.update({"data": data, "sr": sr}),
    )

    stereo2mono_mod.stereo2mono("in.wav", "out.wav", mode="L")

    np.testing.assert_allclose(written["data"][:, 0], stereo[:, 0])
    assert written["sr"] == 48000


def test_amplitude_gain_db_scales_signal(monkeypatch):
    in_data = np.array([[0.1], [-0.2], [0.3]], dtype=np.float32)
    written = {}

    monkeypatch.setattr(amplitude_mod, "read_audio", lambda _p: (in_data.copy(), 44100))

    def fake_write(_out_path, data, sr):
        written["data"] = data
        written["sr"] = sr

    monkeypatch.setattr(amplitude_mod, "write_audio", fake_write)

    amplitude_mod.amplitude(
        "in.wav", "out.wav", gain_db=6.0, normalize=False, loudness=False
    )

    gain = 10.0 ** (6.0 * 0.05)
    np.testing.assert_allclose(written["data"], in_data * gain, rtol=1e-6, atol=1e-8)
    assert written["sr"] == 44100


def test_amplitude_normalize_caps_peak_to_one(monkeypatch):
    in_data = np.array([[0.5], [-0.25], [0.125]], dtype=np.float32)
    written = {}

    monkeypatch.setattr(amplitude_mod, "read_audio", lambda _p: (in_data.copy(), 44100))
    monkeypatch.setattr(
        amplitude_mod,
        "write_audio",
        lambda _out_path, data, sr: written.update({"data": data, "sr": sr}),
    )

    amplitude_mod.amplitude(
        "in.wav", "out.wav", gain_db=12.0, normalize=True, loudness=False
    )

    assert np.isclose(np.max(np.abs(written["data"])), 1.0, atol=1e-7)
    assert written["sr"] == 44100


def test_amplitude_empty_input_round_trips_without_error(monkeypatch):
    empty = np.zeros((0, 1), dtype=np.float32)
    written = {}

    monkeypatch.setattr(amplitude_mod, "read_audio", lambda _p: (empty, 44100))
    monkeypatch.setattr(
        amplitude_mod,
        "write_audio",
        lambda _out_path, data, sr: written.update({"data": data, "sr": sr}),
    )

    amplitude_mod.amplitude("in.wav", "out.wav")

    assert written["data"].shape == (0, 1)
    assert written["sr"] == 44100
