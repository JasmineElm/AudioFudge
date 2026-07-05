import numpy as np

from .io import read_audio, write_audio
from .utils import ensure_mono, normalize_audio


def _variable_quantizer_core(
    input_signal,
    sample_rate=44100,
    frame_size=2048,
    hop_size=512,
    min_quant_bits=4,
    max_quant_bits=16,
):
    """
    Apply a Variable Quantizer Effect—quantization depth varies with RMS amplitude.

    Args:
        input_signal: Input audio array (mono, normalized to ±1)
        sample_rate: Sample rate in Hz (default 44100)
        frame_size: STFT frame size in samples (default 2048)
        hop_size: Hop size in samples (default 512)
        min_quant_bits: Minimum quantization bits (default 4 = 16 levels)
        max_quant_bits: Maximum quantization bits (default 16 = 65536 levels)
        visualize: If True, plot waveform and spectrogram (default False)

    Returns:
        Output audio array with variable quantization applied
    """
    # Ensure input is float64 and normalized
    signal = np.array(input_signal, dtype=np.float64)
    signal = normalize_audio(signal)
    total_samples = len(signal)

    # Frame parameters
    num_frames = (total_samples - frame_size + hop_size) // hop_size + 1
    padded_samples = (num_frames - 1) * hop_size + frame_size
    signal_padded = np.pad(signal, (0, padded_samples - total_samples), mode="constant")
    output = np.zeros_like(signal_padded)
    window_sum = np.zeros_like(signal_padded)

    # Process frames
    for i in range(num_frames):
        start = i * hop_size
        end = start + frame_size
        frame = signal_padded[start:end] * np.hanning(frame_size)
        if len(frame) < frame_size:
            frame = np.pad(frame, (0, frame_size - len(frame)), mode="constant")

        # Calculate RMS for this frame
        rms = np.sqrt(np.mean(frame**2))  # RMS—signal amplitude
        rms = min(rms, 1.0)  # Cap at 1 (normalized input)

        # Map RMS to quantization bits—quiet = coarse, loud = fine
        quant_bits = int(
            min_quant_bits + (max_quant_bits - min_quant_bits) * rms
        )  # Linear mapping
        quant_levels = 2**quant_bits  # Number of quantization levels

        # Quantize frame
        frame_quantized = np.round(frame * quant_levels) / quant_levels
        frame_quantized = normalize_audio(frame_quantized)  # Pre-normalize frame
        output[start:end] += frame_quantized
        window_sum[start:end] += np.hanning(frame_size)

    # Normalize overlap regions (use safe denominator to avoid RuntimeWarning)
    safe_window_sum = np.where(window_sum == 0, 1.0, window_sum)
    output = np.where(window_sum > 0, output / safe_window_sum, output)
    output = output[:total_samples]  # Trim to original length

    # Normalize final output
    output = normalize_audio(output)

    return output


def variable_quantizer(
    in_path,
    out_path,
    sample_rate=44100,
    frame_size=2048,
    hop_size=512,
    min_quant_bits=4,
    max_quant_bits=16,
):
    data, sr = read_audio(in_path)
    data = ensure_mono(data)

    processed = _variable_quantizer_core(
        data,
        sample_rate=44100,
        frame_size=2048,
        hop_size=512,
        min_quant_bits=4,
        max_quant_bits=16,
    )

    write_audio(out_path, processed.reshape(-1, 1), sr)
