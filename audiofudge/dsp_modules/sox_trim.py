"""DSP module for Sox Trim."""

from .io import read_audio, write_audio


def sox_trim(in_path, out_path, start_time=0.0, duration=None):
    """
    Crops an audio file to the specified start time and duration.
    """
    data, sr = read_audio(in_path)
    nsamples = len(data)
    start_samp = int(start_time * sr)
    if duration is not None and duration > 0.0:
        end_samp = start_samp + int(duration * sr)
    else:
        end_samp = nsamples
    start_samp = max(0, min(nsamples, start_samp))
    end_samp = max(0, min(nsamples, end_samp))

    out_data = data[start_samp:end_samp]
    write_audio(out_path, out_data, sr)
