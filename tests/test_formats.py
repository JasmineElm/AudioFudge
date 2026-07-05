import os

import numpy as np
import pytest

from audiofudge.dsp_modules.io import read_audio, write_audio

# OGG, FLAC, AIFF, WAV
SUPPORTED_FORMATS = [".wav", ".flac", ".aiff", ".ogg"]


@pytest.mark.parametrize("ext", SUPPORTED_FORMATS)
def test_audio_format_io(ext, tmp_path):
    """
    Test explicitly saving and loading various soundfile supported formats
    to ensure our io.py wrapper handles them correctly without crashing
    due to invalid sub-types.
    """
    # Create 0.1 seconds of dummy float32 audio
    sr = 44100
    duration = 0.1
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    data = np.sin(2 * np.pi * 440 * t).astype(np.float32)
    data = data[:, np.newaxis]  # 2D array: (samples, channels)

    test_file = str(tmp_path / f"test_audio{ext}")

    # Test writing
    try:
        write_audio(test_file, data, sr)
    except Exception as e:
        pytest.fail(f"write_audio failed for format {ext} with error: {e}")

    assert os.path.exists(test_file), f"File {test_file} was not created"

    # Test reading
    try:
        read_data, read_sr = read_audio(test_file)
    except Exception as e:
        pytest.fail(f"read_audio failed for format {ext} with error: {e}")

    assert read_sr == sr, "Sample rate mismatch"
    assert read_data.shape == data.shape, "Shape mismatch"
    assert read_data.dtype == np.float32, (
        "Dtype mismatch, read_audio must return float32"
    )

    # Since formats like FLAC/OGG compress or quantize, we allow a tolerance for difference.
    max_diff = np.max(np.abs(data - read_data))

    if ext in (".ogg",):  # Lossy format
        assert max_diff < 0.2, f"OGG compression introduced too much error: {max_diff}"
    else:  # Lossless or Float
        assert max_diff < 1e-4, (
            f"Lossless format {ext} introduced too much error: {max_diff}"
        )
