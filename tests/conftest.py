import numpy as np
import pytest


@pytest.fixture
def dummy_audio_data():
    """Generates 1 second of a 440Hz sine wave at 44.1kHz (mono)."""
    sr = 44100
    duration = 1.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    data = np.sin(2 * np.pi * 440 * t).astype(np.float32)
    # io.py ensures 2D array shape (samples, channels)
    return data[:, np.newaxis]


@pytest.fixture
def mock_soundfile(mocker, dummy_audio_data):
    """Mocks soundfile.read and soundfile.write."""
    import soundfile as sf

    def mock_read(file, **kwargs):
        # Always return the dummy audio regardless of path
        return dummy_audio_data.copy(), 44100

    mocker.patch("soundfile.read", side_effect=mock_read)
    mocker.patch("soundfile.write")
    return sf
