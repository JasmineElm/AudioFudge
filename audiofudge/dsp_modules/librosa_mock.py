"""DSP module for Librosa Mock."""

import numpy as np
import scipy.signal


def stft(y, n_fft=2048, hop_length=None, win_length=None, window="hann"):
    if hop_length is None:
        hop_length = n_fft // 4
    if win_length is None:
        win_length = n_fft
    f, t, Zxx = scipy.signal.stft(
        y,
        nperseg=win_length,
        noverlap=win_length - hop_length,
        window=window,
        return_onesided=True,
    )
    return Zxx


def istft(stft_matrix, hop_length=None, win_length=None, window="hann", length=None):
    n_fft = (stft_matrix.shape[0] - 1) * 2
    if hop_length is None:
        hop_length = n_fft // 4
    if win_length is None:
        win_length = n_fft
    t, y = scipy.signal.istft(
        stft_matrix, nperseg=win_length, noverlap=win_length - hop_length, window=window
    )
    if length is not None:
        if len(y) > length:
            y = y[:length]
        else:
            y = np.pad(y, (0, length - len(y)))
    return y


def resample(y, orig_sr, target_sr):
    num_samples = int(len(y) * target_sr / orig_sr)
    return scipy.signal.resample(y, num_samples)


def librosa_mock_frame(y, frame_length, hop_length):
    if len(y) < frame_length:
        return np.zeros((frame_length, 1))
    num_frames = 1 + int((len(y) - frame_length) / hop_length)
    frames = np.lib.stride_tricks.as_strided(
        y,
        shape=(frame_length, num_frames),
        strides=(y.itemsize, hop_length * y.itemsize),
    )
    return frames


def pyin(y, fmin, fmax, sr=22050, frame_length=2048, hop_length=512):
    frames = librosa_mock_frame(y, frame_length, hop_length)
    pitches = []
    voiced_flags = []
    for frame in frames.T:
        corr = np.correlate(frame, frame, mode="full")
        corr = corr[len(corr) // 2 :]
        peaks, _ = scipy.signal.find_peaks(corr)
        if len(peaks) > 0:
            best_peak = peaks[np.argmax(corr[peaks])]
            pitch = sr / best_peak if best_peak > 0 else 0
            if fmin <= pitch <= fmax:
                pitches.append(pitch)
                voiced_flags.append(True)
                continue
        pitches.append(np.nan)
        voiced_flags.append(False)
    return np.array(pitches), np.array(voiced_flags), None


class effects:
    @staticmethod
    def pitch_shift(y, sr, n_steps, bins_per_octave=12, res_type="kaiser_best"):
        factor = 2.0 ** (-n_steps / bins_per_octave)
        return resample(y, sr, int(sr * factor))


class feature:
    @staticmethod
    def rms(y=None, frame_length=2048, hop_length=512):
        if y is None:
            return np.zeros((1, 1))
        frames = librosa_mock_frame(y, frame_length, hop_length)
        rms = np.sqrt(np.mean(frames**2, axis=0))
        return np.array([rms])
