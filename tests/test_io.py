import numpy as np

from audiofudge.dsp_modules.io import read_audio, write_audio


def test_read_audio(mock_soundfile, dummy_audio_data):
    """Test that read_audio correctly returns data and sample rate."""
    data, sr = read_audio("fake_input.wav")

    assert sr == 44100
    assert data.shape == dummy_audio_data.shape
    np.testing.assert_array_equal(data, dummy_audio_data)


def test_write_audio(mock_soundfile, dummy_audio_data, tmp_path):
    """Test that write_audio correctly calls soundfile.write."""
    out_path = str(tmp_path / "fake_output.wav")
    write_audio(out_path, dummy_audio_data, 44100)

    mock_soundfile.write.assert_called_once_with(
        out_path, dummy_audio_data, 44100, subtype="FLOAT", format="WAV"
    )
