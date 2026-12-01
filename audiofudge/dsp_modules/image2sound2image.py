"""DSP module for Image2Sound2Image."""

from pathlib import Path

import numpy as np
from PIL import Image

from .io import read_audio, write_audio
from .mammut_utils import zigzag


def image2sound2image(in_path, out_path, samplerate=44100):
    """
    Image-to-sound and sound-to-image conversion from HyperMammut.
    If the input is an audio file, it converts it to a grayscale image.
    If the input is an image file, it converts it to a WAV audio file.
    """

    in_ext = Path(in_path).suffix.lower()

    if in_ext in (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".gif"):
        # Image -> Sound
        img = Image.open(in_path).convert("L")
        img_data = np.array(img, dtype=np.float32)

        # HyperMammut normalizes the image data to [-1.0, 1.0] and flips vertically
        img_data = np.flipud(img_data)
        img_data = (img_data / 127.0) - 1.0
        img_data = np.clip(img_data, -1.0, 1.0)

        # Run zigzag transformation
        result = zigzag(img_data)

        # Save output audio
        result = result.astype(np.float32)
        write_audio(out_path, result[:, np.newaxis], samplerate)
    else:
        # Sound -> Image
        data, _sr = read_audio(in_path)
        # Convert to mono if multi-channel
        if data.shape[1] > 1:
            smp = np.mean(data, axis=1)
        else:
            smp = data[:, 0]

        # Pad or truncate to a perfect square length n^2 where n is even
        sample_count = len(smp)
        n = int(np.ceil(np.sqrt(sample_count)))
        if n % 2 != 0:
            n += 1
        target_len = n * n
        if sample_count < target_len:
            smp = np.pad(smp, (0, target_len - sample_count), mode="constant")
        else:
            smp = smp[:target_len]

        # Run zigzag transformation
        result = zigzag(smp)

        # Convert the output 2D grid to grayscale image values [0, 255] and flip vertically
        img_data = np.clip(result, -1.0, 1.0)
        img_data = np.flipud((img_data + 1.0) * 127.0)
        img_data = img_data.astype(np.uint8)

        # Save output image
        img = Image.fromarray(img_data, mode="L")
        img.save(out_path)
