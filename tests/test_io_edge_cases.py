import numpy as np

import audiofudge.dsp_modules.io as io_mod


def test_read_audio_requests_float32(monkeypatch):
    calls = []

    def fake_read(path, dtype=None):
        calls.append((path, dtype))
        return np.zeros((4, 1), dtype=np.float32), 44100

    monkeypatch.setattr("soundfile.read", fake_read)

    io_mod.read_audio("in.wav")

    assert calls == [("in.wav", "float32")]


def test_read_audio_promotes_mono_to_2d(monkeypatch):
    mono = np.array([0.1, -0.1, 0.2], dtype=np.float32)

    def fake_read(path, dtype=None):
        _ = (path, dtype)
        return mono, 22050

    monkeypatch.setattr("soundfile.read", fake_read)

    data, sr = io_mod.read_audio("mono.wav")

    assert sr == 22050
    assert data.shape == (3, 1)
    assert data.dtype == np.float32


def test_write_audio_creates_parent_dirs(monkeypatch, tmp_path):
    write_calls = []

    def fake_write(*args, **kwargs):
        write_calls.append((args, kwargs))

    monkeypatch.setattr("soundfile.write", fake_write)

    out_path = tmp_path / "deep" / "nested" / "out.wav"
    data = np.zeros((8, 1), dtype=np.float32)
    io_mod.write_audio(str(out_path), data, 44100)

    assert out_path.parent.exists()
    assert len(write_calls) == 1


def test_write_audio_uses_aiff_format(monkeypatch):
    recorded = {}

    def fake_write(path, data, sr, **kwargs):
        recorded["path"] = path
        recorded["data"] = data
        recorded["sr"] = sr
        recorded["kwargs"] = kwargs

    monkeypatch.setattr("soundfile.write", fake_write)
    io_mod.write_audio("track.aiff", np.zeros((2, 1), dtype=np.float32), 48000)

    assert recorded["path"] == "track.aiff"
    assert recorded["sr"] == 48000
    assert recorded["kwargs"]["subtype"] == "FLOAT"


def test_write_audio_other_formats_use_default_soundfile_write(monkeypatch):
    recorded = {}

    def fake_write(path, _data, sr, **kwargs):
        recorded["path"] = path
        recorded["sr"] = sr
        recorded["kwargs"] = kwargs

    monkeypatch.setattr("soundfile.write", fake_write)
    io_mod.write_audio("track.flac", np.zeros((2, 1), dtype=np.float32), 44100)

    assert recorded["path"] == "track.flac"
    assert recorded["sr"] == 44100
    assert recorded["kwargs"].get("subtype") is None
